# OpenSearch KYC Real-Time Autocomplete

This project provides a real-time OpenSearch-backed autocomplete frontend for municipality, ward, tole, address, and person searches.

## Setup

1. Start OpenSearch with Docker Compose:

```bash
cd c:\Users\HP\Desktop\auto_suggest
docker compose up -d
```

2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python exec.py
```

4. Open the frontend in your browser:

```text
http://localhost:8006/
```

## Notes

- A sample dataset is included in `gulmi_complete_address_dataset.json`.
- The app will create OpenSearch indices and index the sample data automatically if available.
- For real data, replace `gulmi_complete_address_dataset.json` with your dataset and restart.
