# Animated GitHub Profile — Poornaprabath54

This repository is the special profile repository for the GitHub account **Poornaprabath54**. Its README displays 12 SVG cards in a charcoal, orange, gold and sage palette.

## First run
1. Open the repository's **Actions** tab.
2. Select **Render animated profile cards** and choose **Run workflow**.
3. Check **Settings → Actions → General → Workflow permissions** and allow read/write permissions if the workflow cannot push generated cards.

The workflow also refreshes the cards daily and when files under `profile/` change.

## Personal links and content
Edit `profile/config.json` to update the profile text, projects, and social links. The current LinkedIn and email links were added from the details supplied in chat. Coding-platform URLs are blank until you provide those profiles.

## Local rendering
Run `python profile/render.py` with Python 3.10+ and a `GITHUB_TOKEN` environment variable to fetch the live GitHub data. Without a token, the script produces placeholder metrics instead of inventing numbers.

## Notes
The GitHub statistics panel uses the GitHub GraphQL API. Achievement names and competitive-programming counts are illustrative placeholders until real account data is configured; they should not be read as earned achievements or actual scores. SVG animation support can vary by viewing client.
