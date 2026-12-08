FROM python:3.14-slim

# want all dependencies first so that if it's just a code change, don't have to
# rebuild as much of the container
ADD requirements.txt /opt/requestbin/
RUN pip install -r /opt/requestbin/requirements.txt \
    && rm -rf ~/.pip/cache

# the code
ADD requestbin  /opt/requestbin/requestbin/
ADD web.py /opt/requestbin/

# prod turns off the debugger, which must never be reachable from outside
ENV REALM=prod
ENV PORT=8000
EXPOSE 8000

WORKDIR /opt/requestbin

# One process: live updates and in-memory bins are not shared between workers
CMD ["python", "web.py"]
