from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os

load_dotenv()  # Reads from .env file

app = Flask(__name__)

# Change DB filename so your original branch DB remains intact (optional but recommended)
# You can change this to 'sqlite:///rockbands_manytomany.db' or another name
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rockbands_manytomany.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==========================
# ASSOCIATION TABLE
# ==========================
band_albums = db.Table(
    'band_albums',
    db.Column('band_id', db.Integer, db.ForeignKey('bands.BandID'), primary_key=True),
    db.Column('album_id', db.Integer, db.ForeignKey('albums.AlbumID'), primary_key=True)
)

# ==========================
# DATABASE MODELS
# ==========================
class Bands(db.Model):
    BandID = db.Column(db.Integer, primary_key=True)
    BandName = db.Column(db.String(80), nullable=False)
    FormedYear = db.Column(db.Integer)
    HomeLocation = db.Column(db.String(80))
    # Relationship: One band has many members
    members = db.relationship('Members', backref='band', lazy=True)
    # Many-to-many with Albums
    albums = db.relationship('Albums', secondary=band_albums, back_populates='bands', lazy='subquery')

class Members(db.Model):
    MemberID = db.Column(db.Integer, primary_key=True)
    BandID = db.Column(db.Integer, db.ForeignKey('bands.BandID'), nullable=False)
    MemberName = db.Column(db.String(80), nullable=False)
    MainPosition = db.Column(db.String(80))

class Albums(db.Model):
    AlbumID = db.Column(db.Integer, primary_key=True)
    # No single BandID anymore — many-to-many will handle relationships
    AlbumTitle = db.Column(db.String(80), nullable=False)
    ReleaseYear = db.Column(db.Integer)
    # Many-to-many back to Bands
    bands = db.relationship('Bands', secondary=band_albums, back_populates='albums', lazy='subquery')

# ==========================
# ROUTES
# ==========================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/bands/add', methods=['GET', 'POST'])
def add_band():
    if request.method == 'POST':
        new_band = Bands(
            BandName=request.form['bandname'],
            FormedYear=request.form['formedyear'] or None,
            HomeLocation=request.form['homelocation']
        )
        db.session.add(new_band)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_band.html')

@app.route('/members/add', methods=['GET', 'POST'])
def add_member():
    bands = Bands.query.all()
    if request.method == 'POST':
        new_member = Members(
            MemberName=request.form['membername'],
            MainPosition=request.form['mainposition'],
            BandID=request.form['bandid']
        )
        db.session.add(new_member)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_member.html', bands=bands)

@app.route('/albums/add', methods=['GET', 'POST'])
def add_album():
    bands = Bands.query.all()
    if request.method == 'POST':
        # request.form.getlist because the form will allow selecting multiple bands
        selected_band_ids = request.form.getlist('bandid')  # e.g. ['1','3']
        new_album = Albums(
            AlbumTitle=request.form['albumtitle'],
            ReleaseYear=request.form['releaseyear'] or None
        )
        # Attach bands to the album
        for bid in selected_band_ids:
            b = Bands.query.get(int(bid))
            if b:
                new_album.bands.append(b)
        db.session.add(new_album)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_album.html', bands=bands)

@app.route('/bands/view')
def view_by_band():
    bands = Bands.query.all()
    return render_template('display_by_band.html', bands=bands)

@app.route('/bands/view/<int:id>')
def view_band(id):
    band = Bands.query.get_or_404(id)
    return render_template('display_by_band.html', bands=[band])

# Bonus: Albums listing page
@app.route('/albums/view')
def view_albums():
    albums = Albums.query.all()
    return render_template('display_albums.html', albums=albums)

# Create DB if not exists (safe: will create new DB file name)
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
