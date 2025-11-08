from flask import Flask, send_from_directory
from pathlib import Path
from flask_cors import CORS
from .api.schedule_controller import bp
from .di_container import DOWNLOAD_FOLDER

def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    # 下载目录
    app.config["DOWNLOAD_FOLDER"] = Path(DOWNLOAD_FOLDER)
    app.config["DOWNLOAD_FOLDER"].mkdir(exist_ok=True)

    # 注册新版蓝图（仅含 /preview /confirm /leave）
    app.register_blueprint(bp)

    # 静态下载路由
    @app.get("/download/<path:filename>")
    def download(filename):
        return send_from_directory(
            app.config["DOWNLOAD_FOLDER"],
            filename,
            as_attachment=True
        )

    return app