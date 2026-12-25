# Debugging DNS, Ports and TLS with curl, dig and openssl: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.



## 1. Public checks

```bash
dig example.com A +short
dig example.com AAAA +short
dig nope.paddymaddy.invalid
curl -s -o /dev/null -w 'dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} total=%{time_total}\n' https://example.com
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
```

## 2. Lab PKI and servers

```bash
pip install -r requirements.txt
python make_certs.py
python tls_servers.py
```

## 3. Break it (second terminal)

```bash
curl --cacert certs/ca.crt https://localhost:8443/
curl --cacert certs/ca.crt https://localhost:8444/
curl --cacert certs/ca.crt https://localhost:8445/
chmod +x diagnose.sh
./diagnose.sh localhost 8443 / certs/ca.crt; echo $?
./diagnose.sh localhost 8444 / certs/ca.crt; echo $?
./diagnose.sh localhost 8499; echo $?
pytest -q
```
