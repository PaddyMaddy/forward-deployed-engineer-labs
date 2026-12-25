# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
Two new files, nothing else: `SpecialtyController.java` in the `api` package, and its test. The `acl` package stays as it is.
A specialty that no clinician has isn't listed, because the view is built from the clinicians.

```bash
cd vets-service
mvn -B test
```

## The two sentences
The legacy /vets contract is what the old clients read, so it's fixed by the recorded golden file and only the anti-corruption layer may produce it. The specialty view is a question only new clients ask, so it belongs in the new API, where it can change without any old client noticing.
