from config import config
import pandas as pd
import os, re


class artist:
    def __init__(self, artist_name:str='', baseDir = config.music_path):
        self.ok                           = True
        self._track_toplevel_file         = ['opus', 'mp3']
        self._tracks_lyrics_toplevel_file = ['lrc', 'txt']

        self.baseDir     = baseDir
        self.ls          = os.listdir(self.baseDir)
        
        self.artist_name      = artist_name.title()
        self.artists_albums   = None

        #? check if artist enterd exists
        if self.artist_name:
            self.artist_dir = os.path.join(self.baseDir, self.artist_name)
            if os.path.exists(self.artist_dir):
                self.albums()
            else:
                self.ok = False
        else:
            self.ok = False


    #* extract information about albums
    def _parse_album(self, album_name:str):
        """Return (album_name, year_or_None)."""
        album_pattern = re.compile(r'^(.+?)(?:\s*\((\d{4})\))?$')
        m = album_pattern.match(album_name)
        album_name = str(m.group(1).strip())
        year = int(m.group(2)) if m.group(2) else None
        return album_name, year


    def _album_info(self, album_name:dict):
        df = pd.DataFrame(self.artists_albums)
        return df[df['album_name'] == album_name].iloc[0].to_dict()


    def albums(self, to_DataFrame=False):
        if not self.artists_albums:
            _albums             = os.listdir(self.artist_dir)
            self.artists_albums = [ {
                "album_name_from_disk": album,
                'album_name': parsed[0],
                'album_year': parsed[1],
                'tracks_avilable': len(os.listdir(str(os.path.join(self.artist_dir, album)))),
                'artist_name': self.artist_name,
                'path': str(os.path.join(self.artist_dir, album))
                } for index, album in enumerate(_albums) if os.path.isdir(os.path.join(self.artist_dir, _albums[index])) 
                    for parsed in [self._parse_album(album)] ]
            
        if to_DataFrame:
            return pd.DataFrame(self.artists_albums)
        return self.artists_albums


    #* extract informaion about track from audio file's name
    def _track_number_key(self, filename: str):
        TRACK_NUM = re.compile(r'^(\d+)')
        m = TRACK_NUM.match(filename)
        return int(m.group(1)) if m else float('inf')  # unnumbered files go last


    def _parse_track(self, filename: str):
        TRACK_RE = re.compile(
            r'^(?P<number>\d+)\.\s*'           # "01. "
            r'(?:(?P<artist>.+?)\s+-\s+)?'     # optional "Artist - " (needs spaces around dash)
            r'(?P<title>.+?)'                  # track name
            r'(?:\.(?P<ext>[^.]+))?$'          # extension
            )
        m = TRACK_RE.match(filename)
        if not m:
            return None

        artist = m.group('artist')

        return {
            'track_number': int(m.group('number')),
            'artist_name':  artist,
            'track_name':   m.group('title').strip(),
            'toplevel_file': m.group('ext'),
        }


    def tracks(self, album_name:str):
        if self.ok and album_name:
            df               = pd.DataFrame(self.artists_albums)
            album_path       = df[df['album_name'] == album_name].iloc[0].to_dict().get('path')
            _tracks_avilable = os.listdir(album_path)

            return {
                'tracks': sorted(
                    [ track for track in _tracks_avilable if self._parse_track(track).get('toplevel_file') in self._track_toplevel_file ], 
                        key=self._track_number_key),
                'tracks_lyrics': sorted(
                    [ track for track in _tracks_avilable if self._parse_track(track).get('toplevel_file') in self._tracks_lyrics_toplevel_file ], 
                        key=self._track_number_key)
            }



class artist_lens(artist):
    def __init__(self, artist_name:str):
        self.ok          = True
        self.artist_name = artist_name

        if self.artist_name:
            super().__init__(
                artist_name=self.artist_name,
            )
    
    def tracks_with_no_lyrics(self, album_name:str):
        if self.ok:
            _tracks     = self.tracks(album_name)
            _album_info = self._album_info(album_name)

            #* test one: check if `tracks` equle `tracks_lyrics`
            if not len(_tracks.get('tracks')) == len(_tracks.get('tracks_lyrics')):
                return [ 
                    {
                        'artist_name': _album_info.get('artist_name'),
                        'album_name': _album_info.get('album_name'),
                        'track': self._parse_track(track),
                        'path': _album_info.get('path'),
                    } for track in _tracks.get('tracks') if self._parse_track(track).get('track_name') not in [ self._parse_track(track_lyric).get('track_name') for track_lyric in _tracks.get('tracks_lyrics') ] ]

            return False



if __name__ == "__main__":
    lens = artist_lens('The Weeknd')
    # print(lens.artists_albums)
    print(lens.tracks_with_no_lyrics('After Hours'))
    # print(lens.tracks_with_no_lyrics('Beauty Behind the Madness'))