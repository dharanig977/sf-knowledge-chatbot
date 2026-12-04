# SAP HANA Cloud Setup (free tier / trial)

This guide gets you a free SAP HANA Cloud database with the **vector engine** and connects the chatbot to it. Allow **30 to 45 minutes** (instance creation alone can take 10 to 20 minutes). SAP renames screens from time to time, so if a label differs slightly, look for the closest match. SAP's own step-by-step tutorials are linked at the end.

> ⚠️ **Trial and free-tier instances stop automatically every night.** Before every session (and before the demo!), open HANA Cloud Central and **Start** the instance. Starting takes a few minutes.

## Step 1: Create an SAP BTP trial account

**What:** SAP Business Technology Platform (BTP) is SAP's cloud platform. **Why:** HANA Cloud runs inside BTP. **Where:** you only need it to create the database and get its connection details.

1. Go to https://account.hanatrial.ondemand.com and sign up (or log in) with an SAP account.
2. Choose a region close to you (for example, US East or Europe). Wait until "Your trial account is ready".
3. Click **Go To Your Trial Account**. You'll see a subaccount called **trial**.

## Step 2: Subscribe to SAP HANA Cloud tools

1. In the **trial** subaccount, open **Services → Service Marketplace**.
2. Search for **SAP HANA Cloud**, click it, then **Create** and choose the **tools** plan (subscription). Finish the wizard.
3. Go to **Security → Users**, select your user, and assign the role collection **SAP HANA Cloud Administrator**. Log out and back in so the role takes effect.

## Step 3: Create the HANA instance

1. Open **Services → Instances and Subscriptions** and click **SAP HANA Cloud** (under Subscriptions). This opens **SAP HANA Cloud Central**.
2. Click **Create Instance** → **SAP HANA Cloud, SAP HANA Database**.
3. Fill in:
   - **Instance name:** `sfknowledge`
   - **Administrator password** for user **DBADMIN**: choose a strong one and save it (you'll put it in `.env`)
4. In **Connections**, choose **Allow all IP addresses** (simplest for a demo; restrict it later for anything real).
5. Leave other settings at their defaults and click **Create**.
6. Wait until the status shows **Running** (10 to 20 minutes).

💡 The vector engine (`REAL_VECTOR`, `COSINE_SIMILARITY`) is included in current HANA Cloud versions. Older instances created before 2024 may need an upgrade.

## Step 4: Copy the connection details

1. In HANA Cloud Central, click your instance, then **Copy → SQL Endpoint** (it looks like `xxxxxxxx-xxxx-....hana.trial-us10.hanacloud.ondemand.com:443`).
2. Split it into host and port and put them in `.env`:

```ini
VECTOR_DB=hana
HANA_HOST=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.hana.trial-us10.hanacloud.ondemand.com
HANA_PORT=443
HANA_USER=DBADMIN
HANA_PASSWORD=the-password-you-chose
HANA_SCHEMA=
```

Leave `HANA_SCHEMA` empty to use DBADMIN's own schema.

## Step 5 (recommended): Create a dedicated user

Using DBADMIN works, but a dedicated user is better practice. In HANA Cloud Central, open **SQL Console** (or Database Explorer) and run:

```sql
CREATE USER SFBOT PASSWORD "Choose-A-Strong-Passw0rd" NO FORCE_FIRST_PASSWORD_CHANGE;
ALTER USER SFBOT DISABLE PASSWORD LIFETIME;
```

Then set `HANA_USER=SFBOT` and `HANA_PASSWORD=...` in `.env`. The user owns its own schema `SFBOT`, where the tables will be created.

## Step 6: Test and load

```bash
python -m scripts.check_setup     # should show ✅ Database 'hana' connected
python -m scripts.ingest          # creates KB_ARTICLES and KB_CHUNKS, loads 50 articles
```

## Step 7: Look at your data in HANA

Open **SQL Console** in HANA Cloud Central and try:

```sql
-- the articles (body is an NCLOB)
SELECT ARTICLE_ID, TITLE, DIRECTORY, WORD_COUNT FROM KB_ARTICLES ORDER BY ARTICLE_ID;

-- chunks and their vector size
SELECT CHUNK_ID, TITLE, CARDINALITY(EMBEDDING) AS DIMS FROM KB_CHUNKS LIMIT 5;

-- vector search inside HANA: chunks most similar to chunk KB-TOF-001#1
SELECT TOP 5 c.CHUNK_ID, c.TITLE,
       COSINE_SIMILARITY(c.EMBEDDING, ref.EMBEDDING) AS SCORE
FROM KB_CHUNKS c, (SELECT EMBEDDING FROM KB_CHUNKS WHERE CHUNK_ID = 'KB-TOF-001#1') ref
ORDER BY SCORE DESC;
```

The last query is the same similarity search the chatbot does, but run directly in SQL. Notice that the top results all come from the Time Off directory.

## The tables the app creates

```sql
CREATE COLUMN TABLE KB_ARTICLES (
    ARTICLE_ID     NVARCHAR(20)   PRIMARY KEY,
    TITLE          NVARCHAR(300)  NOT NULL,
    DIRECTORY      NVARCHAR(100)  NOT NULL,
    DIRECTORY_SLUG NVARCHAR(50),
    SUMMARY        NVARCHAR(1000),
    TAGS           NVARCHAR(500),
    OWNER          NVARCHAR(100),
    LAST_UPDATED   DATE,
    WORD_COUNT     INTEGER,
    BODY           NCLOB
);

CREATE COLUMN TABLE KB_CHUNKS (
    CHUNK_ID     NVARCHAR(40)  PRIMARY KEY,
    ARTICLE_ID   NVARCHAR(20)  NOT NULL,
    CHUNK_INDEX  INTEGER,
    DIRECTORY    NVARCHAR(100),
    TITLE        NVARCHAR(300),
    CONTENT      NCLOB,
    EMBEDDING    REAL_VECTOR(768)
);
```

## Troubleshooting

| Error | Fix |
|---|---|
| Connection timeout / cannot connect | Instance is **stopped**: start it in HANA Cloud Central. Check **Allowed connections** includes your IP |
| `authentication failed` | Wrong user or password, or the password expired: reset it in HANA Cloud Central |
| `invalid datatype: REAL_VECTOR` | Instance version too old: create a new instance |
| SSL certificate error | Make sure `hdbcli` is up to date: `pip install -U hdbcli` |
| `insufficient privilege` | Use DBADMIN, or create the dedicated user as in Step 5 |

## SAP's official tutorials

- [Start using SAP HANA Cloud free tier in SAP BTP trial](https://developers.sap.com/tutorials/hana-cloud-mission-trial-2-ft.html)
- [Provision an instance of SAP HANA Cloud](https://developers.sap.com/tutorials/hana-cloud-deploying.html)
- [Understand the SAP HANA Cloud free tier](https://developers.sap.com/tutorials/hana-cloud-mission-trial-1)
