# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## The two new cases
`cases.json` has the owner search for Franklin and the page of owner 3. Both only read, and they sit before the case that creates an owner.

Record again on a freshly started Java 8 app, because the golden file needs the new answers, then check the upgraded app:

```bash
python characterize.py record http://127.0.0.1:9901 golden/legacy-java8.json
python characterize.py check http://127.0.0.1:9902 golden/legacy-java8.json
```

There are now 18 cases instead of 16. Until you record again, the test that compares the golden file with the cases fails, as it should. Never record on the upgraded app: that would only prove the new app equals itself.

## Two lines for the client
- Your project has two builds, Maven and Gradle. We brought both to the same versions, but please choose one and remove the other, because the next upgrade can easily miss one of them.
- The OpenRewrite recipes for Spring and Java are under the Moderne Source Available License. Your own engineers may run them on your code; for us to run them as a paid service, we would need a commercial license first.
