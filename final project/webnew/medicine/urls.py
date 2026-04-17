from django.contrib import admin
from django.urls import path, include
from medicine.views import index,graph,search,departsearch
urlpatterns = [
    path('index',index, name='index'),
    path('graph',graph, name='graph'),
    path('search',search, name='search'),
    path('departsearch',departsearch, name='departsearch'),

]
