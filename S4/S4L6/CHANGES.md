# Changes to these exercise files

- `triage.py`: `addr = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0][4][0]` is now `pick the IPv4 address first (see exercise_fixed/triage.py)`. On Windows localhost resolves to ::1 first, but the lab servers listen on 127.0.0.1, so ports 8443 and 8444 report layer=tcp and two tests fail.
