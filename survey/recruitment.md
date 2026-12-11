# Recruiting the raters

The target is 30–40 valid responses, with 20 as the floor. Expect roughly one
response for every four or five people approached, so plan on contacting about
150 people. Approach them in three waves a few days apart rather than all at
once, so you can see which channel is working.

Three rules that protect the study:

1. **Say it is a student research survey, every time.** Never present it as
   anything else, and never send it through an employer's channel without
   permission from whoever runs that channel.
2. **Never send it to a list you were not given.** No scraping, no buying lists,
   no bcc'ing a hundred strangers. A smaller honest sample beats a larger one
   you cannot describe in the method section.
3. **Do not chase individuals.** One message, one reminder at most. People who
   do not reply have declined.

---

## LinkedIn message (direct, to someone you know or who works in agile delivery)

> Hi [name] — I'm doing my MS Project Management research on how agile IT teams
> prioritise risk, and I need practitioners' judgement rather than more theory.
> It's an anonymous 12–15 minute survey: rating 53 well-known project risks for
> how important they are and how much control a team has over them. No name,
> employer or email is collected. Would you be willing? [link]
>
> Happy to send you the findings when it's done.

## LinkedIn or community post (groups, with the moderator's permission)

> **Which project risks actually matter, and which can a team do anything about?**
>
> I'm a MS Project Management student researching risk prioritisation in agile IT
> projects. I'm comparing what a model trained on project records ranks as
> important against what experienced practitioners say.
>
> The survey is anonymous, takes 12–15 minutes, and uses a published set of 53
> risk factors. No personal details are collected. If you've worked on an agile
> IT project in any role, your judgement is what I need. [link]
>
> I'll post a summary of the results here once the data is in.

## To your own cohort or alumni group

> Hi all — I need about 30 practitioners for the survey part of my research on
> risk prioritisation in agile IT projects. Anonymous, 12–15 minutes, 53 risks
> rated for importance and control. If you've worked on an agile IT project,
> please take it; if you know someone who has, please pass it on. [link]
>
> Thanks — happy to return the favour for your own data collection.

---

## Before the link goes out

- [ ] The form has been read end to end by three practitioners (the comprehension
      check). Only the agile framing text may change as a result; the 53 items may
      not, because the instrument is adopted.
- [ ] A test submission has been made and exported, and
      `python3 analysis/stage2_practitioner_analysis.py <export>.csv` ran on it
      without the "rating columns not found" error.
- [ ] The institution name and contact are filled into the consent page.
- [ ] The form collects no email address and is not set to collect respondent
      identity. In Google Forms check Settings → Responses → "Collect email
      addresses" is **off**.

## While it is open

Keep a simple log, because the paper has to report it: the date each wave went
out, roughly how many people it reached, and the running response count. The
screening exclusions come from the analysis script, so those you do not have to
count by hand.
