from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp, tempfile, os, re, requests
COBALT=['https://api.cobalt.liubquanti.click/','https://cobaltapi.cjs.nz/','https://cobaltapi.squair.xyz/']
app=Flask(__name__); CORS(app)
@app.get('/health')
def health(): return jsonify(ok=True)
@app.get('/audio')
def audio():
    url=request.args.get('url','')
    if not re.search(r'(youtube\.com|youtu\.be)',url): return jsonify(error='bad url'),400
    for base in COBALT:
        try:
            r=requests.post(base,json={'url':url,'downloadMode':'audio','audioFormat':'mp3'},headers={'Accept':'application/json'},timeout=20)
            j=r.json()
            if j.get('url'):
                from flask import redirect
                return redirect(j['url'])
        except Exception: pass
    tmp=tempfile.mkdtemp()
    opts={'format':'bestaudio/best','outtmpl':tmp+'/a.%(ext)s','postprocessors':[{'key':'FFmpegExtractAudio','preferredcodec':'mp3'}],'quiet':True,'noplaylist':True}
    try:
        with yt_dlp.YoutubeDL(opts) as y: info=y.extract_info(url,download=True)
        f=[os.path.join(tmp,x) for x in os.listdir(tmp) if x.endswith('.mp3')][0]
        return send_file(f,as_attachment=True,download_name=(info.get('title','audio')[:80]+'.mp3'))
    except Exception as e: return jsonify(error=str(e)[:500]),500
if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.environ.get('PORT',10000)))
