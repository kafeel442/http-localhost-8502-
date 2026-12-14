# Mall Customer Dashboard

A Streamlit analytics dashboard for exploring `Mall_Customers.csv`, with interactive
Plotly charts, sidebar filters, CSV uploads, paged results, and filtered-data downloads.
Large datasets are cached and scatter plots are sampled for responsiveness.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy with GitHub and Streamlit Community Cloud

1. Push this project to a GitHub repository. Include `app.py`, `requirements.txt`, and `Mall_Customers.csv`.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and create an app.
3. Select the repository and branch, and set the main file path to `app.py`.
4. Deploy. Streamlit Cloud installs the packages listed in `requirements.txt`.

The default CSV is loaded from the same directory as `app.py`, so keep it in the
repository root. Visitors can also upload another CSV with the same required columns.
