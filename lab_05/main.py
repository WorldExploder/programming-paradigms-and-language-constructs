import argparse
from telegram_labs.launch import run
from telegram_labs.demo import demo

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--demo', action='store_true')
    args = parser.parse_args()
    demo(5) if args.demo else run(5)
