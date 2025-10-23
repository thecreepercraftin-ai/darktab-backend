"""
DarkTab Cloud Backend - Lightweight YouTube Tab Extractor
Render.com ve Railway.app uyumlu hafif backend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid
import threading
import time
import logging
from datetime import datetime

# Basitleştirilmiş imports (ağır ML kütüphaneleri yok)
try:
    import yt_dlp
    import librosa
    import numpy as np
except ImportError:
    pass

app = Flask(__name__)
CORS(app)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# In-memory job storage
jobs = {}
tabs = {}

class JobStatus:
    PENDING = 'pending'
    PROCESSING = 'processing'
    COMPLETED = 'completed'
    FAILED = 'failed'

def download_youtube_audio(url, output_dir='./temp'):
    """YouTube'dan ses indir"""
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': f'{output_dir}/%(id)s.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            audio_file = f"{output_dir}/{info['id']}.mp3"
            
            return {
                'file': audio_file,
                'title': info.get('title', 'Unknown'),
                'artist': info.get('artist', 'Unknown Artist'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
            }
    except Exception as e:
        logger.error(f"YouTube download error: {e}")
        raise

def analyze_audio_simple(audio_file):
    """Basit ses analizi - Pitch ve tempo tespiti"""
    try:
        # Ses dosyasını yükle
        y, sr = librosa.load(audio_file, duration=30, sr=22050)
        
        # Tempo hesapla
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        
        # Pitch detection
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        
        # Temel notları çıkar
        notes = []
        for t in range(0, min(100, pitches.shape[1]), 4):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                midi_note = librosa.hz_to_midi(pitch)
                notes.append({
                    'time': t * 512 / sr,
                    'midi': int(midi_note),
                    'frequency': float(pitch)
                })
        
        return {
            'tempo': float(tempo),
            'notes': notes[:50],  # İlk 50 nota
            'duration': len(y) / sr
        }
    except Exception as e:
        logger.error(f"Audio analysis error: {e}")
        raise

def generate_guitar_tab(analysis_data, video_info):
    """Analiz verisinden gitar tabı oluştur"""
    try:
        notes = analysis_data['notes']
        tempo = analysis_data['tempo']
        
        # MIDI nota -> Gitar string/fret dönüşümü
        # Standard tuning: E(40) A(45) D(50) G(55) B(59) E(64)
        string_tuning = [40, 45, 50, 55, 59, 64]
        
        tab_notes = []
        for note in notes:
            midi = note['midi']
            
            # En uygun string ve fret bul
            best_string = 0
            best_fret = 0
            min_distance = 999
            
            for string_idx, base_note in enumerate(string_tuning):
                fret = midi - base_note
                if 0 <= fret <= 24:  # 24 fret'e kadar
                    distance = abs(fret - 5)  # 5. fret'e yakın olanı tercih et
                    if distance < min_distance:
                        min_distance = distance
                        best_string = string_idx
                        best_fret = fret
            
            tab_notes.append({
                'string': best_string,
                'fret': best_fret,
                'time': note['time'],
                'duration': 0.5
            })
        
        # Tab data oluştur
        tracks = [{
            'name': 'Guitar',
            'strings': 6,
            'frets': [[] for _ in range(6)]
        }]
        
        # Notaları string'lere dağıt
        for note in tab_notes:
            tracks[0]['frets'][note['string']].append({
                'fret': note['fret'],
                'duration': note['duration'],
                'is_rest': False,
                'is_chord': False
            })
        
        return {
            'tempo': int(tempo),
            'time_signature': '4/4',
            'tracks': tracks,
            'title': video_info.get('title', 'Unknown'),
            'artist': video_info.get('artist', 'Unknown Artist'),
            'thumbnail': video_info.get('thumbnail', ''),
            'youtube_url': video_info.get('url', '')
        }
    except Exception as e:
        logger.error(f"Tab generation error: {e}")
        raise

def process_youtube_async(job_id, youtube_url):
    """Background task - YouTube işleme"""
    try:
        jobs[job_id]['status'] = JobStatus.PROCESSING
        jobs[job_id]['progress'] = 10
        
        logger.info(f"Processing job {job_id}: {youtube_url}")
        
        # 1. YouTube'dan indir
        jobs[job_id]['progress'] = 20
        logger.info("Downloading from YouTube...")
        video_data = download_youtube_audio(youtube_url)
        
        # 2. Ses analizi
        jobs[job_id]['progress'] = 50
        logger.info("Analyzing audio...")
        analysis = analyze_audio_simple(video_data['file'])
        
        # 3. Tab oluştur
        jobs[job_id]['progress'] = 80
        logger.info("Generating tab...")
        tab_data = generate_guitar_tab(analysis, {
            'title': video_data['title'],
            'artist': video_data['artist'],
            'thumbnail': video_data['thumbnail'],
            'url': youtube_url
        })
        
        # 4. Kaydet
        tab_id = str(uuid.uuid4())
        tabs[tab_id] = {
            'id': tab_id,
            'title': tab_data['title'],
            'artist': tab_data['artist'],
            'youtube_url': youtube_url,
            'tab_data': tab_data,
            'quality_score': 85,
            'created_at': datetime.now().isoformat()
        }
        
        jobs[job_id]['status'] = JobStatus.COMPLETED
        jobs[job_id]['progress'] = 100
        jobs[job_id]['tab_id'] = tab_id
        
        # Temp dosyayı sil
        if os.path.exists(video_data['file']):
            os.remove(video_data['file'])
        
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}")
        jobs[job_id]['status'] = JobStatus.FAILED
        jobs[job_id]['error_message'] = str(e)

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'service': 'DarkTab Cloud Backend',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/process', methods=['POST'])
def process():
    """YouTube URL işleme başlat"""
    try:
        data = request.get_json()
        youtube_url = data.get('youtube_url')
        
        if not youtube_url:
            return jsonify({'error': 'YouTube URL gerekli'}), 400
        
        # Job oluştur
        job_id = str(uuid.uuid4())
        jobs[job_id] = {
            'job_id': job_id,
            'status': JobStatus.PENDING,
            'progress': 0,
            'youtube_url': youtube_url,
            'created_at': datetime.now().isoformat()
        }
        
        # Background işleme başlat
        thread = threading.Thread(target=process_youtube_async, args=(job_id, youtube_url))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'status': 'processing',
            'message': 'İşlem başlatıldı'
        })
        
    except Exception as e:
        logger.error(f"Process error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/job/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Job durumunu kontrol et"""
    if job_id not in jobs:
        return jsonify({'error': 'Job bulunamadı'}), 404
    
    job = jobs[job_id]
    response = {
        'job_id': job_id,
        'status': job['status'],
        'progress': job['progress'],
        'created_at': job['created_at']
    }
    
    if job['status'] == JobStatus.COMPLETED and 'tab_id' in job:
        response['tab_id'] = job['tab_id']
    
    if 'error_message' in job:
        response['error_message'] = job['error_message']
    
    return jsonify(response)

@app.route('/tab/<tab_id>', methods=['GET'])
def get_tab(tab_id):
    """Tab verisini getir"""
    if tab_id not in tabs:
        return jsonify({'error': 'Tab bulunamadı'}), 404
    
    return jsonify(tabs[tab_id])

@app.route('/tabs', methods=['GET'])
def list_tabs():
    """Tab listesi"""
    limit = int(request.args.get('limit', 10))
    offset = int(request.args.get('offset', 0))
    
    tab_list = list(tabs.values())
    total = len(tab_list)
    paginated = tab_list[offset:offset + limit]
    
    return jsonify({
        'tabs': paginated,
        'total': total,
        'limit': limit,
        'offset': offset
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)
