import eventlet
eventlet.monkey_patch()

from celery_app import celery
import task  
