import argparse
from accessmap.scope import check
from accessmap.db import new_pro, find_pro, add_id, list_id, add_resource, list_resources
from accessmap.scope import in_scope
import json 
from accessmap.db import add_rule, list_rules

def main():
    parser = argparse.ArgumentParser(prog="accessmap")
    sub = parser.add_subparsers(dest="command", required=True)
    p_add  = sub.add_parser("project-add")
    p_list = sub.add_parser("project-list")
    id_add = sub.add_parser("id-add")
    id_list = sub.add_parser("id-list")
    res_add = sub.add_parser("res-add")
    res_list = sub.add_parser("res-list")
    rule_add = sub.add_parser("rule-add")
    rule_list = sub.add_parser("rule-list")
    rule_add.add_argument("--project", required = True)
    rule_add.add_argument("--role", required = True)
    rule_add.add_argument("--resource-id", type = int, required=True)
    rule_add.add_argument("--expected", required = True)
    rule_add.add_argument("--version", default= "v1") 
    rule_add.add_argument("--oracle", default="{}")
    rule_list.add_argument("--project", required = True)
    rule_list.add_argument("--version", default=None)
    id_add.add_argument("--project", required=True)
    id_list.add_argument("--project", required=True)
    res_add.add_argument("--project", required=True)
    res_list.add_argument("--project", required=True)
    id_add.add_argument("--label", required=True)
    id_add.add_argument("--role", required=True)
    res_add.add_argument("--path", required=True)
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
        return

    if args.command == "project-list":
        f = find_pro()
        if not f:
            print("no projects found here")
        else:    
            for r in f:
                print(r["id"], r["name"], r["base_origin"])
        return

    proj = find_pro(args.project)
    if not proj:
        print("project not found here ")
        return
    if args.command == "id-add":
        add_i = add_id(proj["id"], args.label, args.role)
        print(add_i)

    if args.command == "id-list":
        l = list_id(proj["id"])
        if not l:
            print("no identites found here")
        else:
            for r in l:
                print(r["id"], r["label"], r["role"])

    if args.command == "res-add":            
        if args.path.startswith("/"):
            add_res = add_resource(proj["id"], args.path)
            print(add_res)
        else:
            in_s = in_scope(proj["base_origin"], args.path)
            if not in_s:
                print("out of scope")
            else:
                add_res = add_resource(proj["id"], args.path)
                print(add_res)
    if args.command == "res-list":

        ls = list_resources(proj["id"])
        if not ls:
            print("no resource found here")
        else:
            for rs in ls:
                print(rs["id"], rs["method"], rs["path"], rs["source"])

    if args.command == "rule-add":
        try:
            proj_1 = args.oracle
            Json = json.loads(proj_1)
           
            new = add_rule(proj["id"], args.version, args.role, args.resource_id, args.expected, args.oracle) 
            print(new)
        except json.JSONDecodeError:
            print("there has been json error")
            return  
        except ValueError:
            print("expected should be allow , deny")
            return

    if args.command == "rule-list":
        rl = list_rules(proj["id"], args.version)
        if not rl:
            print("it's empty")
        else:
            for ls in rl:
                print(ls["id"], ls["version"], ls["role"], ls["method"], ls["path"], ls["expected"], ls["oracle_json"])


if __name__ == "__main__":
    main()

        