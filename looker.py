from artist import (
    artist,
    artist_lens
)

from _lrclib import lrclib
from logger import logger
from tqdm import tqdm
import os

log = logger()

class album_looker(artist_lens, lrclib):
    def __init__(self, artist_name:str, album_name:str):
        self.artist_name = artist_name
        self.album_name  = album_name

    def _create_lrc_file(self, track_data:dict, lryics_text:str):
        _track_number        = track_data.get('track', {}).get('track_number')
        _track_name          = track_data.get('track', {}).get('track_name')
        _artist_name          = track_data.get('track', {}).get('artist_name')
        _track_path          = track_data.get('path')
        _track_number_format = f"0{_track_number}" if _track_number <= 9 else _track_number
        
        if _artist_name:
            filename = f'{_track_number_format}. {_artist_name} - {_track_name}.lrc'
        else:
            filename = f'{_track_number_format}. {_track_name}.lrc'
        
        with open(os.path.join(_track_path, filename), 'x', encoding='utf-8') as lrc_file:
            lrc_file.write(lryics_text)
            lrc_file.close()
        return True


    def fillup(self):
        lens            = artist_lens(self.artist_name)
        track_no_lyrics = lens.tracks_with_no_lyrics(self.album_name)
        
        if track_no_lyrics:
            for track in tqdm(track_no_lyrics, desc=f"Downlaod {self.artist_name} Tracks Lyrics Missing ..."):
                _search_box = {
                        'track_name': track.get('track', {}).get('track_name', ''),
                        'artist_name': track.get('artist_name'),
                        "album_name": track.get('album_name')
                    }
                
                log.write(
                    level='debug',
                    message=f'[album_looker.fillup]: search box: {_search_box}'
                )
                
                lrcapi = lrclib(search_box=_search_box)
                try:
                    lyrics = lrcapi.search_lyrics(
                        lyrics_type='synced', 
                        index=0
                    )
                    if lyrics:
                        self._create_lrc_file(
                            track_data=track,
                            lryics_text=lyrics
                        )
                except IndexError as e:
                    log.write(
                        level='warning',
                        message=f'[album_looker.fillup]: IndexError: I am Here! | Message: {e}'
                    )
                    return False
            return True
        
        log.write(
            level='info',
            message=f'[album_looker.fillup]: all tracks has lyrics'
        )

        return None


def checkem_all():
    artists = artist().ls
    for artist_name in artists:
        for album in artist(artist_name=artist_name).artists_albums:
            print('*-'*15, f"{artist_name} - {album.get('album_name')}", '*-'*15)
            looker = album_looker(
                artist_name=artist_name,
                album_name=album.get('album_name')
            )
            looker.fillup()   
        
    return True



if __name__ == "__main__":
    print(checkem_all())
