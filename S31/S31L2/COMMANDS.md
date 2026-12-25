# Golden-Master Tests and Seams on Legacy Code: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Python

```bash
cd final
python golden_master.py record
python golden_master.py check
python golden_master.py check billing_v2
pytest -q
```

## 2. Java

From the `final` folder, go to the Java project next to it:

```bash
cd ../java
mvn -q test
```

The first run fails on purpose (no approved file yet). Create the folder for the approved file once, then copy the received file into it.

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force src/test/resources/golden
Copy-Item target/statement.received.txt src/test/resources/golden/statement.approved.txt
mvn test
```

macOS / Linux:

```bash
mkdir -p src/test/resources/golden
cp target/statement.received.txt src/test/resources/golden/statement.approved.txt
mvn test
```
