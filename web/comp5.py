import requests
from requests.adapters import HTTPAdapter, Retry    
from requests.exceptions import SSLError
import json
import datetime
from threading import Timer
import re
import json



class Updater:
    def __init__(self):
        self.URL = "https://www.oref.org.il/warningMessages/alert/History/AlertsHistory.json"
        self.display = []
        self.update_freq = 0.3
        self.play_time = datetime.timedelta(seconds=20)
        self.display_time = datetime.timedelta(days = 0, hours =  0, minutes=10)
        self.res = []
        self.OREF_HEADERS = {
            "Referer": "https://www.oref.org.il/",
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/json",
        }
        self.alertURL = "https://www.oref.org.il/WarningMessages/alert/alerts.json"
        self.last_alerts = []
        self.last_data = []

    def get(self):
        return self.res
    
    def start_update(self):
        print('>>> Update started')
        self.update()

    def get_names(self, string):
        string1 = string
        del_words = [' - דרום העיר', ' - צפון', ' - מערב', ' - דרום', ' - מזרח', ' - מרכז העיר']
        for i in del_words:
            string = string.replace(i, '')
        if re.match('אשדוד', string):
            string = 'אשדוד'
            return [string], [string1]
        split_s = [', ', ' ו']
        for i in split_s:
            string = string.replace(i, ',')
            string1 = string1.replace(i, ',')
        res = string.split(',')
        res1 = string1.split(',')
        for i in range(len(res)):
            all_spaces = True
            for j in res[i]:
                if j != ' ':
                    all_spaces = False
            if all_spaces:
                res.remove(res[i])
            all_spaces = True
            for j in res1[i]:
                if j != ' ':
                    all_spaces = False
            if all_spaces:
                res1.remove(res1[i])
        return res, res1
    
    def get_items(self, el):
        names, names_full = self.get_names(el['name'])
        result = []
        for n, i in enumerate(names):
            new_element = el.copy()
            new_element['name'] = i
            try:
                name_full = names_full[n]
            except Exception as e:
                name_full = i
            new_element['name_full'] = name_full
            result.append(new_element)
        return result

    def update(self):
        delta = datetime.timedelta(hours=0) 
        today = datetime.date.today() + delta
        try:
            res2 = requests.get(self.alertURL, headers=self.OREF_HEADERS)
        except Exception as e:
            print(">>> Unable to get alerts")
            Timer(self.update_freq, self.update).start()
            return 0
        
        if res2.text != '\ufeff\r\n':
            try:
                data_alerts = json.loads(res2.text[1:])
                print(data_alerts)
            except Exception as e:
                print('>>> Unable to load JSON.')
                print(res2.text)
                Timer(self.update_freq, self.update).start()
                return 0
            else:
                print(f'>>> Got {len(data_alerts["data"])} alerts')
                new_alerts = []
                for n, i in enumerate(data_alerts['data']):
                    el = {'id' : f'{data_alerts["id"]}{n}','name':i, 'desc' : data_alerts['title'], 'alertTime':datetime.datetime.now() + delta, 'category':int(data_alerts['cat']), 'type':'alert'}
                    new_alerts += self.get_items(el)
                data_alerts = new_alerts.copy()
                print(data_alerts, self.last_alerts)
                for n, i in enumerate(data_alerts):
                    already_in = False
                    new_in_data = True
                    for j in self.display:
                        if j['name'] == i['name']:
                            already_in = True
                            break

                    for j in self.last_alerts:
                        if j['name'] == i['name']:
                            new_in_data = False
                            break
                    if new_in_data or not already_in:
                        self.display.append(i)
        else:
            data_alerts = []
        self.last_alerts = data_alerts
        try:
            res = requests.get(self.URL, params={'lang':'he', 'fromDate': str(today-self.display_time), 'toDate' : str(today), 'mode':1}, timeout=5)
            #print(res.url)
        except Exception as e:
            print(">>> Unable to get history")
            Timer(self.update_freq, self.update).start()
            return 0
        
        try:
            data_history = json.loads(res.text)
        except Exception as e:
            print('>>> Unable to load JSON.')
            print(res.text)
            Timer(self.update_freq, self.update).start()
            return 0
        
        new_data = []
        for i in data_history:
            date = datetime.datetime.strptime(i['date'], '%d.%m.%Y').date()
            time = datetime.time.fromisoformat(i['time'])
            alertTime = datetime.datetime.combine(date, time)
            items = self.get_items({'id' : i['rid'], 'name':i['data'], 'desc' : i['category_desc'], 'alertTime':alertTime, 'category':int(i['category']), 'type':'history'})
            new_data += items
            #print(i['name'], i['name_full'])
        data_history = new_data.copy()
        for i in data_history:
            found = False
            for j in self.display:
                if j['name'] == i['name']:
                    found = True
                    break
            if not found:
                self.display.append(i)

        new_display = []
        for i in self.display:
            #print(i)
            if (datetime.datetime.now() + delta - i['alertTime']) <= self.display_time:
                new_display.append(i)
        self.display = new_display.copy()

        self.display.sort(key= lambda x: x['alertTime'], reverse=True)
    
        
        locs = json.load(open("web/data/data4.json", "r"))
        res = {'data':[]}
        lost = 0
        caught = 0
        lost_list = json.load(open("web/data/lost.json", "r"))
        for i in self.display:
            names, a = self.get_names(i['name'])
            play_audio = datetime.datetime.now() + delta - i['alertTime'] <= self.play_time
            for name in names:
                found = False
                for j in range(len(locs.keys())):
                    if re.fullmatch(name, list(locs.keys())[j]) or re.fullmatch(list(locs.keys())[j], name):
                        pos = {'lat':list(locs.values())[j]['pos'][0], 'lng':list(locs.values())[j]['pos'][1]}
                        res['data'].append({'name':name, 'play' : play_audio, 'desc' : i['desc'], 'name_full' : i['name_full'], 'found' : 1, 'position':pos, 'category':i['category'], 'type':i['type'], 'alertTime':i['alertTime'].strftime("%d/%m/%y %H:%M:%S")})
                        found = True
                        caught += 1
                        break
                if not found:
                    res['data'].append({'name':name, 'play' : play_audio, 'desc' : i['desc'], 'name_full' : i['name_full'], 'found' : False, 'category':i['category'], 'type':i['type'], 'alertTime':i['alertTime'].strftime("%d/%m/%y %H:%M:%S")})
                    if name not in lost_list['data']:
                        lost_list['data'].append(name)
                    lost += 1
        texts = []
        for i in res['data']:
            found_group = False
            play_audio = datetime.datetime.now() + delta - datetime.datetime.strptime(i['alertTime'], "%d/%m/%y %H:%M:%S") <= self.play_time
            el = {'name':i['name'], 'numCat' : i['category'], 'category':i['desc'], 'name_full':i['name_full'], 'alertTime': i['alertTime'], 'play':play_audio}
            for j in range(len(texts)):
                for n in texts[j]:
                    if n['alertTime'] == el['alertTime'] and n['category'] == el['category']:
                        found_group = True 
                        break
                if found_group:
                    texts[j].append(el)
            if not found_group:
                texts.append([el])
        res['texts'] = texts
        json.dump(lost_list, open("web/data/lost.json", "w"))
        print('>>>', caught, lost)
        res['time'] = (datetime.datetime.now() + delta).strftime("%d/%m/%y %H:%M:%S")
        self.res = res
        
        Timer(self.update_freq, self.update).start()

updater = Updater()
if __name__ == '__main__':
    updater.start_update()
