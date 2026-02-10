import argparse
from . import download, analyze, morse, generate_test_video


def main(argv=None):
    parser = argparse.ArgumentParser(prog='insta_blink_analyzer')
    sub = parser.add_subparsers(dest='cmd')

    dld = sub.add_parser('download')
    dld.add_argument('url')
    dld.add_argument('--out', help='output filename', default=None)

    ana = sub.add_parser('analyze')
    ana.add_argument('input')
    ana.add_argument('--out', default='blinks.json')

    trans = sub.add_parser('translate')
    trans.add_argument('input')
    trans.add_argument('--dot-ms', type=float, default=250.0)

    gen = sub.add_parser('generate-test')
    gen.add_argument('--out', default='test_blinks.mp4')

    args = parser.parse_args(argv)
    if args.cmd == 'download':
        path = download.download_instagram(args.url, args.out)
        print('Downloaded to', path)
    elif args.cmd == 'analyze':
        events = analyze.analyze_blinks(args.input)
        analyze.save_blinks_json(events, args.out)
        print(f'Wrote {len(events)} blink events to {args.out}')
    elif args.cmd == 'translate':
        import json
        morse_str = morse.blinks_to_morse(json.load(open(args.input)), dot_dash_ms=args.dot_ms)
        text = morse.morse_to_text(morse_str)
        print('Morse:', morse_str)
        print('Text :', text)
    elif args.cmd == 'generate-test':
        generate_test_video.generate_video(args.out)
        print('Wrote', args.out)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
