<img width="494" height="493" alt="Screenshot 2026-12-23 at 8 38 23 AM" src="https://github.com/user-attachments/assets/2cfe24ca-f0c3-4ad5-a3c9-8c317526cfcc" />
<img width="494" height="493" alt="Screenshot 2026-12-23 at 8 38 23 AM" src="https://github.com/user-attachments/assets/d61f2a9a-1245-4805-bcd4-cfbcb1cc5678" />
# CoachBot AI

A virtual coach for young athletes, built with Streamlit and the Gemini API.

**Live app:** _add your Streamlit Cloud link_

## Problem and solution
Many young players cannot get a professional coach or a tailored routine. CoachBot takes an athlete's sport, position, age, injuries, goal, intensity, diet and allergies, then writes advice to match.

## Research notes
_Confirm each point against a source you have read before submitting._
- Training demands differ by sport and position, such as repeated sprints for a midfielder and bowling workload for a fast bowler.
- Young athletes need gradual increases in load, rest days and good technique before heavy resistance.
- Return from injury should be staged and cleared by a doctor or physiotherapist.
- AI output can be wrong, so a coach should review it.

## References
Suggested by the assignment brief. Keep only those you read and used.
- https://ai.google.dev/gemini-api/docs/prompting-strategies
- https://www.ncbi.nlm.nih.gov/books/NBK566046/
- https://exrx.net/Lists/WorkoutMenu
- https://www.eatright.org/
- https://tijer.org/tijer/papers/TIJERC001307.pdf

## Model and settings
- Model: `gemini-3.8-flash`, through the `google-genai` library. The brief names Gemini 1.5, which is not available to new projects.
- If it is busy, the app tries `gemini-3.7-flash`, then `gemini-3.5-flash-lite`. The log records which one answered.
- This model ignores temperature, top-p and top-k, so tuning uses coaching styles instead.

| Style | Thinking level | Instruction |
| --- | --- | --- |
| Careful | low | Conservative, established advice |
| Balanced | medium | Proven advice with some variety |
| Creative | medium | Inventive drills within safety limits |

## Prompt design
Each request has three parts: a system instruction with safety rules, the athlete profile, and one feature task with the chosen style.

The 10 features:
1. Position workout
2. Injury recovery plan
3. Tactical coaching
4. Week of nutrition
5. Warm-up and cool-down
6. Stamina builder
7. Mobility routine
8. Hydration plan
9. Match-day mindset
10. Weekly schedule

The full wording of each is in the `FEATURES` dictionary in `app.py`.

## Testing and results
Fill this in from your own runs. The app's CSV log holds every prompt and response.

| Test case | Style | What was good | What was wrong | Change made |
| --- | --- | --- | --- | --- |
| Fast bowler, knee strain | Careful | | | |
| Fast bowler, knee strain | Creative | | | |
| Goalkeeper, shoulder and ankle injuries | Balanced | | | |
| Sprinter, vegan, nut allergy | Balanced | | | |

## Screenshots
_Add screenshots of the start screen, a generated plan and your API key page (key hidden)._

## Run locally
```
pip install -r requirements.txt
export GEMINI_API_KEY="your-key"
streamlit run app.py
```
On Windows PowerShell, use `$env:GEMINI_API_KEY="your-key"` instead of `export`.

## Deploy
1. Push `app.py`, `requirements.txt` and `README.md` to GitHub.
2. In Streamlit Cloud, create an app from the repository.
3. Add `GEMINI_API_KEY = "your-key"` under Secrets. Never commit the key.
