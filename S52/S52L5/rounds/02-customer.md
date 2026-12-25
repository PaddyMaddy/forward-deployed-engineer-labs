# Mock round 2: customer conversation (30 minutes, role play)

## Setup
Interviewer plays Maddy, Head of Operations at a sample retailer. Candidate (Paddy) is the forward deployed engineer.
Situation: the pilot chatbot answered 31% of questions wrongly in week 1. Maddy is upset and wants to stop the project.

## Transcript of a strong round (abridged)
Maddy: Your bot told customers the wrong return window. I'm getting complaints. Why should we continue?
Paddy: You're right to be upset; customers got wrong answers from us. Can I first check I understand the impact:
       how many complaints, and were any refunds refused because of it?
Maddy: Twelve complaints. No refunds refused yet.
Paddy: Thank you. Here is what happened: the help-center page changed on Monday and our index still had the old page.
       That's on us; we had no freshness check. Today I switched the bot to answer returns questions only with a
       citation to the live page, and I re-indexed. I'd like to show you the 50 questions from yesterday with today's answers.
Maddy: And if it happens again?
Paddy: Three changes: a nightly freshness check that alerts us when a source page changes, a weekly eval on real
       questions you can see, and a rule that the bot hands over to your team whenever it cannot cite. I'd propose we
       review the numbers together on Friday; if accuracy on returns is not above 95%, we pause the returns topic.
Maddy: Fine. Friday.

## Rubric (1-4 each)
| Criterion | What 4 looks like |
|---|---|
| Listening and empathy | acknowledges impact before explaining |
| Ownership | no blame on the customer or the model vendor |
| Clarity | cause, fix, prevention in plain words |
| Commitment | specific next step, date and a measurable exit criterion |
