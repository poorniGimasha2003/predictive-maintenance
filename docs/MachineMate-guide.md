# MachineMate: user guide and project notes

I built MachineMate to practise the full data and ML stack for my internship interview. This document explains what the web app is for, how to use it step by step, what it is good at, and where it falls short.

![How MachineMate works](how-it-works.png)

## 1. Why this project matters

In a factory, a machine that breaks down suddenly stops production, and the repair is usually more expensive than fixing it early. Most places either repair machines after they break, or change parts on a fixed schedule even when nothing is wrong. **Predictive maintenance** is a third way: use the machine's readings to guess which machine is likely to fail soon, and fix that one first.

MachineMate does two jobs:

1. It tells a supervisor **which machines are at risk and why**, using a machine learning model and some safety rules.
2. It tells them **what to do about it**, using a chat assistant (Gearly) that answers from the company's own maintenance manuals.

The second part is what I think makes it useful. A percentage alone doesn't help a supervisor much. A short list of steps does.

## 2. How to use it

Everyone who signs in is a **supervisor**. There are no other roles.

### Step 1: Sign in

The first supervisor account is made from the terminal with `python create_user.py`. After that, supervisors can add other supervisors on the Users page.

![Login page](screenshots/01-login.png)

### Step 2: Upload the maintenance manuals

Go to **Manuals** and choose the files (PDF, Markdown or text, up to 25 MB). Gearly only answers from these files, so nothing works well until at least one manual is uploaded. The page shows how many pages and sections each file was split into. A supervisor can remove a manual at any time.

I wrote four practice manuals for this project (they are in `docs/manuals/`), because I did not have real ones.

![Manuals page](screenshots/02-manuals.png)

### Step 3: Add a machine

Machines are not loaded from the dataset. A supervisor types them in. Click **Add machine** and fill in the name, the product type (L, M or H) and the five sensor readings. Under each box there is a short hint with the usual range, so you know what a normal value looks like.

![Add machine form](screenshots/03-add-machine.png)

When you press **Save and predict**, the model gives the machine a chance of failure straight away.

### Step 4: Read the result

On the machine page you see the readings, the predicted chance of failure, and a box called **What needs attention**. The box lists the reasons in plain words, with the action to take. Readings can be edited later with **Edit readings**, and the risk is calculated again each time. The History table at the bottom records every change, with who made it and when.

My risky example, Lathe-01, has tool wear of 220 minutes and a high wear x torque value, so the app shows **High risk** and Gearly opens by itself.

![High risk machine with Gearly](screenshots/04-high-risk-machine.png)

A healthy machine looks like this. The reasons box simply says nothing needs attention, and Gearly stays closed until you click it.

![Low risk machine](screenshots/06-low-risk-machine.png)

### Step 5: Ask Gearly

Gearly is the chat assistant. It has a short "New to AI chat?" guide and a few suggested questions, so a person who has never used a chatbot can still start. Ask in plain words, for example "What should I do about overstrain?". The answer is a short list of numbered steps, with the first one marked **Do this first**.

![Gearly answer](screenshots/05-gearly-steps.png)

If the manuals don't contain the answer, Gearly says so and does not guess. This is on purpose, because a wrong instruction about a machine is worse than no instruction.

![Gearly cannot find the answer](screenshots/07-gearly-not-found.png)

## 3. How the risk is decided

The status comes from two things together.

- **The model.** A Random Forest trained on the AI4I 2020 dataset (10,000 machine records, only 3.4% of them failures). If the failure chance is above 0.3 the machine is High risk, and above 0.1 it is on watch.
- **The safety rules from the manuals.** These check things like tool wear above 200 minutes, a small gap between process and air temperature, power outside a safe range, and overstrain (wear x torque above the limit for the product type). The rules give the readable reason and the action.

I used both because the model alone cannot explain itself, and the rules alone do not learn from data.

## 4. Benefits

- A supervisor sees the risky machines first, instead of checking everything by hand.
- Every warning comes with a reason and a first step.
- Beginners can use the chat because of the built-in guide and suggested questions.
- Answers come only from the company's own manuals, so the advice matches their procedures.
- Everything runs on one laptop. The language model is local, so no manual text is sent to an outside service.
- The History table gives a record of who changed which reading and when.

## 5. Limitations

I want to be honest about these, because they matter when someone asks about the project.

- **The data is synthetic.** The AI4I dataset is made to look like real industry data, but it is not from a real plant. The model shows the method, it is not ready for a real factory.
- **The model misses some failures.** On machines it had not seen (a held-out 20%), it caught 46 of 68 failures (about 68%), with 7 false alarms. That is why the manual rules are there, and why a person should always make the final decision.
- **Readings are typed in by hand.** The app is only as good as the numbers a supervisor enters.
- **Gearly is small.** It runs Llama 3.2 (3B) on my laptop. Its steps are usually clear, but sometimes one step is vague, like step 3 in my screenshot. A bigger model would do better.
- **The practice manuals were written by me.** Real manuals would be longer and messier. Scanned PDFs need OCR first, because the app reads text only.
- **Only one role.** Every user can do everything, including deleting machines and manuals.
- **It runs only on my computer.** I tried to prepare an online version, but free hosting cannot run a local language model and loses stored data on restart, so I left it out.

## 6. Future improvements

- Alert acknowledgement: a supervisor marks that they have seen a warning, and the history records it.
- Train the model on real data from a plant, and check it again.
- Try a bigger language model for Gearly (for example Llama 3.1 8B) and compare the answers.
- Add more manuals and test how well Gearly finds the right section.
- Add separate roles, so that only some users can delete machines and manuals.
- Show a chart of a machine's risk over time, using the history that is already saved.

## 7. Tech used

Python, PySpark (exploring the data), scikit-learn (the model), Chroma (searching the manuals), Ollama with Llama 3.2 (the chat assistant), FastAPI, SQLite, JWT login, React and Vite.
