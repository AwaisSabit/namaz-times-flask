"""Run the NamazTimes development server."""

from namaztimes import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
