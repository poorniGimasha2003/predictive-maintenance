# MachineMate: predictive maintenance web app

Machine records go in, failure risk comes out. A small web app lets supervisors see which machines are at risk, why, and what to do, and chat with an assistant (Gearly) that answers from the maintenance manuals.

MachineMate was built to learn the modern data and ML stack end to end: **PySpark, scikit-learn, RAG with a vector database, a local LLM, FastAPI and React**.

## What the app does

Everyone signs in as a **supervisor**. A supervisor can:

- add machines and edit their sensor readings (the failure risk is predicted again each time), and delete machines
- upload and remove maintenance manuals (PDF, Markdown or text)
- chat with **Gearly**, the maintenance assistant, which pops up on high-risk machines and answers with step-by-step instructions from the uploaded manuals
- add other supervisors on the Users page

Pages: login, machines, add machine, machine detail (readings, risk, what to do, change history), manuals, users.

Nothing is loaded from the dataset into the app. Machines exist only when a supervisor enters them.

## Screenshots

![Login](docs/screenshots/01-login.png)

![A high-risk machine, with Gearly open](docs/screenshots/04-high-risk-machine.png)

<img src="docs/screenshots/05-gearly-steps.png" alt="Gearly answering with numbered steps" width="360">

Step-by-step use, benefits, limits and future ideas are in the [user guide](docs/MachineMate-guide.md).

## How it works

![How MachineMate works](docs/how-it-works.png)

- **Model**: Random Forest with class weights (only 3.4% of rows are failures), alert threshold 0.3. `save_model.py` first tests on a held-out 20% (it catches about 68% of failures, 46 of 68, with 7 false alarms), then trains the final model on all records. Readings outside the range the model has seen get a warning.
- **Status** combines two things: the model's failure probability, and the safety rules from the maintenance manual (tool wear, heat gap, power range, overstrain). The rules give the human-readable reason and the action to take.
- **Assistant (RAG)**: manuals are split into sections and stored in Chroma. A question finds the closest sections, and a local LLM answers using only those. If the answer isn't in the manuals it says so. Answers list the file and page they came from.
- **Security**: passwords hashed with bcrypt, signed login tokens (JWT, 12 hours), role checks on every endpoint, login attempts limited, uploads checked for type and size.

## Honest limits
- The model learned from the AI4I 2020 dataset, which is **synthetic data modelled on real industry**, as its authors describe it. It is not from a real plant.
- Sensor readings are typed in by a supervisor.
- There are no accounts until you create one (`python create_user.py`). No demo data or passwords ship with the app.
- The practice manuals in `docs/manuals/` were written for this project. Upload them on the Manuals page, or your own PDFs. Scanned PDFs need OCR first.
- The model misses about a third of failures on unseen data, so the manual-based rules matter and a person should always make the final call.

## Dataset
[AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset) (UCI): 10,000 machine readings with air/process temperature, rotational speed, torque, tool wear and a failure label.

- About 3.4% of rows are failures (339 of 10,000), so the data is **imbalanced**.
- The columns `TWF, HDF, PWF, OSF, RNF` describe the *cause* of a failure, so they are excluded when training (**data leakage**).

## Key findings
| | Failed | Normal |
|---|---|---|
| Avg torque (Nm) | 50.2 | 39.6 |
| Avg tool wear (min) | 143.8 | 106.7 |
| Avg wear x torque | 7187.9 | 4213.8 |

Failed machines have higher torque and more tool wear. The combined `wear_torque` feature separates the groups more strongly than either column alone. Those numbers (recall 0.72, precision 0.79, F1 0.75) come from `model.py`, an earlier experiment at the default threshold. The 68% recall quoted above comes from `save_model.py`, which uses the tuned alert threshold of 0.3 on a different 20% split.

## Project layout
```
explore.py, features.py, model.py                    data exploration and experiments (PySpark, scikit-learn)
save_model.py                                       tests on a held-out 20%, then trains the final model on all the data
create_user.py                                      creates the first supervisor account
docs/make_manuals.py                                writes the practice manuals into docs/manuals/ (needs: pip install reportlab)
rag.py, ask.py, assistant.py                        first RAG experiments (command line)
api.py                                              FastAPI entry point
server/                                             auth, roles, machines + prediction, manuals, chat
frontend/                                           React app (Vite)
docs/manuals/                                       practice maintenance manuals (PDF)
docs/MachineMate-guide.md, docs/screenshots/        user guide and screenshots
```

## How to run

**1. Data and model (once)**
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

export JAVA_HOME=$(/usr/libexec/java_home -v 17)   # Java 17 for PySpark
# download the dataset from the link above and save it as data/ai4i.csv
python explore.py
python features.py
python model.py
python save_model.py       # trains the model and prints how it does on unseen machines
python create_user.py      # make your first supervisor account
```

**2. Assistant model (once)**: install [Ollama](https://ollama.com), then `ollama pull llama3.2:3b`. Keep the Ollama app running.

**3. Start the API** (terminal 1)
```bash
source venv/bin/activate
uvicorn api:app --reload
```

**4. Start the web app** (terminal 2)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. The API's own docs are at http://127.0.0.1:8000/docs.

Sign in with the account you made using `python create_user.py`. Supervisors add everyone else on the Users page.

**5. Try it**: sign in, upload the four PDFs from `docs/manuals/` on the Manuals page, then add a machine (for example type L, air 300, process 310, speed 1300, torque 65, tool wear 220) and watch Gearly pop up.

## What I learned
- **PySpark** is useful for exploring and cleaning data, but a small dataset like this one trains fine in scikit-learn.
- **Imbalanced data**: with only 3.4% failures, accuracy is misleading. I used class weights, recall and precision, and a tuned alert threshold.
- **Data leakage**: columns that describe the cause of a failure must not be used to predict it.
- **RAG**: splitting manuals into sections, searching them with a vector database, and making the LLM answer only from what it finds.
- **A model is not enough**: combining its probability with the manual's safety rules gives answers a person can act on.

## Next steps
- [ ] Alert acknowledgement and history
- [ ] Train on data from a real plant

## Tech
Python, PySpark, scikit-learn, FastAPI, Chroma, Ollama (Llama 3.2), SQLite, JWT, React, Vite, Java 17
