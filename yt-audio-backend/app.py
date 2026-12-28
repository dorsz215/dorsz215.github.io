from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp, tempfile, os, re
app=Flask(__name__); CORS(app)
@app.get('/health')
def health(): return jsonify(ok=True)
@app.get('/audio')
def audio():
    url=request.args.get('url','')
    if not re.search(r'(youtube\.com|youtu\.be)',url): return jsonify(error='bad url'),400
    tmp=tempfile.mkdtemp()
    opts={'format':'bestaudio/best','outtmpl':tmp+'/a.%(ext)s','postprocessors':[{'key':'FFmpegExtractAudio','preferredcodec':'mp3'}],'quiet':True,'noplaylist':True}
    try:
        with yt_dlp.YoutubeDL(opts) as y: info=y.extract_info(url,download=True)
        f=[os.path.join(tmp,x) for x in os.listdir(tmp) if x.endswith('.mp3')][0]
        return send_file(f,as_attachment=True,download_name=(info.get('title','audio')[:80]+'.mp3'))
    except Exception as e: return jsonify(error=str(e)[:500]),500
if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.environ.get('PORT',10000)))
