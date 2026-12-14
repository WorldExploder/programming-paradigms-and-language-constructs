"""Минимальный клиент официального Bot API на стандартной библиотеке."""
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class TelegramError(RuntimeError):
    def __init__(self, code=0):
        super().__init__('Ошибка Telegram API' + (f' ({code})' if code else ''))
        self.code = code


class TelegramAPI:
    def __init__(self, token):
        self.token = token

    def call(self, method, payload):
        request = Request(f'https://api.telegram.org/bot{self.token}/{method}',
                          data=json.dumps(payload).encode('utf-8'),
                          headers={'Content-Type': 'application/json'})
        try:
            with urlopen(request, timeout=40) as response:
                answer = json.load(response)
        except HTTPError as error:
            raise TelegramError(error.code) from None
        except (URLError, TimeoutError, ValueError):
            raise TelegramError() from None
        if not answer.get('ok'):
            raise TelegramError(answer.get('error_code', 0))
        return answer['result']

    def send(self, chat_id, text, keyboard=None):
        # Запас относительно ограничения Telegram в 4096 символов.
        for start in range(0, len(text), 3000):
            payload = {'chat_id': chat_id, 'text': text[start:start + 3000]}
            if keyboard:
                payload['reply_markup'] = keyboard
            self.call('sendMessage', payload)

    def document(self, document):
        if document.get('file_size', 100001) > 100000:
            raise ValueError('Файл должен быть не больше 100 КБ')
        if not document.get('file_name', '').lower().endswith('.txt'):
            raise ValueError('Нужен файл TXT в UTF-8')
        metadata = self.call('getFile', {'file_id': document['file_id']})
        try:
            with urlopen(f'https://api.telegram.org/file/bot{self.token}/{metadata["file_path"]}', timeout=40) as response:
                data = response.read(100001)
            if len(data) > 100000:
                raise ValueError('Файл должен быть не больше 100 КБ')
            return data.decode('utf-8-sig')
        except UnicodeDecodeError:
            raise ValueError('Сохраните файл в UTF-8') from None
        except (URLError, TimeoutError):
            raise TelegramError() from None
