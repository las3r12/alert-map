from django.shortcuts import render
from django.http import JsonResponse
import web.comp6 as comp
import datetime
import os

def index(request):
    return render(request, 'index2.html')

def update(request):
    data = comp.updater.get()
    return JsonResponse(data)

def restart():
    file = open('last_restart', 'w')
    print('*' * 10 + "\n*RESTART*\n" + '*'*10)
    file.write(datetime.datetime.now().__str__())
    file.close()
    os.system("pkill -9 python && sh start.sh")
