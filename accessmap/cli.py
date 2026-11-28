import argparse
from accessmap.scope import check
from accessmap.db import new_pro, find_pro

def main():
    parser = argparse.ArgumentParser(prog="accessmap")
    sub = parser.add_subparsers(dest="command", required=True)
    p_add  = sub.add_parser("project-add")
    p_list = sub.add_parser("project-list")
    p_add.add_argument("--name", required=True)
    p_add.add_argument("--url", required=True)
    args = parser.parse_args()

    if args.command == "project-add":
        try:
            ch = check(args.url)
        except ValueError:
            print("invalid url")
            return
        n = new_pro(args.name, ch)
        print(n)

    if args.command == "project-list":
        f = find_pro()
        if not f:
            print("no projects found here")
        else:    
            for r in f:
                print(r["id"], r["name"], r["base_origin"])
       


if __name__ == "__main__":
    main()

        