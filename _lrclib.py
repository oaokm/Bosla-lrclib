import os, pylrc, requests, re
from lrclib import LrcLibAPI
from time import sleep
import pandas as pd

from logger import logger

log = logger()

class lrclib:
    def __init__(self, search_box:dict, search_by="search_lyrics", limit:int= 10):
        self.ok             = True
        self.api            = LrcLibAPI(user_agent="my-app/0.0.1")
        self.search_box_key = ["query", "track_name", "artist_name", "album_name"]
        self.search_box     = search_box
        self.search_by      = search_by
        self.limit          = limit
        
        #? if there's extra key on `search_box`, it's shoud be reject
        if not self._search_box_cheaker():
            self.ok = False

        self.search_results = None
        

    def _search_box_cheaker(self) -> bool:
        if False in [ key in self.search_box_key for key in self.search_box ]:
            return False
        return True
    

    def remove_extra_track_name(self, track_name:str):
        return re.sub(r"\s*\([^)]*\)", "", track_name).strip()


    def _search_request(self, _try_agein_limit:int=3, _delay=3):
        _try_agein_count  = 0
        _orgin_track_name = self.search_box.get('track_name', None)
        while _try_agein_count < _try_agein_limit:
            try:
                result = self.api.search_lyrics(
                    query=self.search_box.get('query', None),
                    #//: after watch why there's no reuslts, my conclusion there're extra text on `track_name` that 
                        #//: will be displayed. so you have to write a funcation remove that extra
                    track_name=self.search_box.get('track_name', None),
                    artist_name=self.search_box.get('artist_name', None),
                    album_name=self.search_box.get('album_name', None)  
                )
                if result:
                    if self.search_box['track_name'] != _orgin_track_name:
                        self.search_box['track_name'] = _orgin_track_name
                        log.write(
                            level='debug',
                            message=f"[lrclib._search_request]: + back `track_name` to his first title | title: {self.search_box['track_name']}"
                        )
                        
                    return result
                
                #? Caes Zero: if the first connection is HTTP 200, and result is empty probably that's mean a track isn't in  
                    #?  album list at lrclib's database for some-reason
                if _try_agein_count < 1:
                    self.search_box['album_name'] = None

                    log.write(
                        level='debug',
                        message=f'[lrclib._search_request]: - Remove `album_name` from search_box'
                    )
                

                #? Caes One: if the second connection is HTTP 200, and result are still empty. it's highly the extra text
                    #? on `track_name` have something with not resulting.
                elif _try_agein_count == 1:
                    self.search_box['track_name'] = self.remove_extra_track_name(self.search_box['track_name'])
                    
                    log.write(
                        level='debug',
                        message=f"[lrclib._search_request]: - Change on `track_name` (Reomve the extra) | Before: {_orgin_track_name} / After: {self.search_box['track_name']}"
                    )


                log.write(
                    level='warning',
                    message=f'[lrclib._search_request]: #{_try_agein_count} | No results :( | delay for {_delay} sec...'
                )

                _try_agein_count += 1
                sleep(_delay)
            
            except requests.exceptions.ConnectionError as e:
                log.write(
                    level='warning',
                    message=f'[lrclib._search_request]: #{_try_agein_count} | (requests.exceptions.ConnectionError): {e}'
                )
                _try_agein_count += 1
        self.ok = False
        return False
                

    def _search(self) -> pd.DataFrame:
        if self.ok:
            match self.search_by:
                case "search_lyrics":
                    results = self._search_request()

                    if results:
                        data = {
                            "id":[ result.id for result in results[:self.limit] ],
                            'artist_name': [ result.artist_name for result in results[:self.limit] ],
                            "album_name": [ result.album_name for result in results[:self.limit] ],
                            "track_name": [ result.track_name for result in results[:self.limit] ],
                            "duration": [ result.duration for result in results[:self.limit] ],
                            "plain_lyrics_exist": [ bool(result.plain_lyrics) for result in results[:self.limit] ],
                            "synced_lyrics_exist": [ bool(result.synced_lyrics) for result in results[:self.limit] ],
                            "plain_lyrics": [ result.plain_lyrics for result in results[:self.limit] ],
                            "synced_lyrics": [ result.synced_lyrics for result in results[:self.limit] ]
                        }

                        self.search_results = pd.DataFrame(data)
                        return self.search_results
                    
                    log.write(
                        level='warning',
                        message=f'[lrclib._search]: Failed to get results!'
                    )
                    
                    return False
                case _:
                    print('^_^')

            return self.search_results
        
    
    def _pick(self, lyrics_type:str, index:int=0) -> str:
        if self.ok:
            df_type_filter = self.search_results[ self.search_results[f'{lyrics_type}_lyrics_exist'] == True ]
            
            #? `index` shoud be between 0 to dataframe's cloumn number
            if (0 <= index < df_type_filter.shape[0]):
            
                if df_type_filter.shape[0] >= 1 :
                    return df_type_filter.iloc[0][f'{lyrics_type}_lyrics']
                else:
                    print('No Result on this type')
            
            raise IndexError(f"Out of Range. the shape of search results is {df_type_filter.shape}")

        log.write(
            level='warning',
            message=f'[lrclib._pick]: ok: {self.ok}'
        )
        return False

    def search_lyrics(self, lyrics_type='synced', index=0) -> str|bool:
        if self.ok:
            if self.search_results is None:
                self._search()

            match lyrics_type:
                case 'synced':
                    return self._pick(
                        lyrics_type='synced',
                        index=index
                    )
                case "plain":
                    return self._pick(
                        lyrics_type='plain',
                        index=index
                    )
                case _:
                    return False        



if __name__ == "__main__":
    lrc=lrclib(search_box={
        'track_name': "How Do I Make You Love Me？",
        'artist_name': "The Weeknd",
        # "album_name": "Dawn FM"
    })
    print(lrc._search())
    # dua = lrc.search_lyrics(
    #     lyrics_type='synced', 
    #     index=0
    # )
    # print(dua)