from urllib.parse import urlparse

def check(url):
    parse = urlparse(url)
    scheme = parse.scheme.lower()
    if scheme in ("http", "https") :
        if parse.hostname:
            host = parse.hostname.lower()
            port = parse.port
            if not port:
                if scheme == "https":
                    port = 443
                else:
                    port = 80
            return f"{scheme}://{host}:{port}"
    raise ValueError("Invalid url")

def in_scope(base_origin, target_url):
    try: 
        check_t = check(target_url)
        check_b = check(base_origin)
        if check_t == check_b:
            return True
        else:
            return False
    except ValueError:
        return False

    