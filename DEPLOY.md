# Deployment Instructions

## 1. Push to GitHub

Since I cannot directly access your GitHub account, run these commands in your local terminal:

1. **Create a new repository** on GitHub (e.g., named `ats-ai-evaluator`).
2. **Push your code**:
   ```bash
   # Already initialized locally, just link remote
   git remote add origin https://github.com/YOUR_USERNAME/ats-ai-evaluator.git
   git branch -M main
   git push -u origin main
   ```

## 2. Deploy to Render

1. Log in to [dashboard.render.com](https://dashboard.render.com/).
2. Click **New +** and select **Blueprint**.
3. Connect your GitHub account if not already connected.
4. Select the `ats-ai-evaluator` repository.
5. Render will automatically detect the `render.yaml` file and set up the service.
6. Click **Apply**.

Your API will be live at `https://ats-ai-evaluator.onrender.com` (or similar URL) in a few minutes.

## 3. Verify Deployment

Once live, you can test the health endpoint:
```
GET https://<your-render-url>/health
```
