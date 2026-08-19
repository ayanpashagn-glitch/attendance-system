# Attendance System - No dlib (not required)

This version replaces `face_recognition`/`dlib (not required)` with OpenCV Haar face detection + LBPH recognition.

## 1. Create the environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 2. Add reference photos
Put one clear photo per person in `images/`:
```text
images/
  Ayan.jpg
  Rahul.jpg
  Student3.jpg
```
The filename becomes the recognized name.

## 3. Run the webcam
```powershell
python run_local.py
```
Press `Q` to quit.

For another camera:
```powershell
python run_local.py --camera 1
```

## 4. Run dashboard
In another PowerShell, activate the same venv and run:
```powershell
python -m streamlit run dashboard.py
```

Open the URL Streamlit prints, normally http://localhost:8501.

## Notes
- No `face_recognition` package is used.
- No `dlib (not required)` is used.
- LBPH confidence is a distance; lower is better. Default recognition threshold is 75. If it recognizes strangers, try 60. If it misses the real person, try 85.
- Use clear, front-facing reference images for best results.
