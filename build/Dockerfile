FROM ubuntu:22.04
ARG DEBIAN_FRONTEND=noninteractive
RUN dpkg --add-architecture i386 && apt-get update && apt-get install -y --no-install-recommends \
    build-essential bzip2 ca-certificates wget python2.7 python3 libc6:i386 libstdc++6:i386 \
    && rm -rf /var/lib/apt/lists/*
RUN wget -q https://launchpad.net/gcc-arm-embedded/4.8/4.8-2013-q4-major/+download/gcc-arm-none-eabi-4_8-2013q4-20131204-linux.tar.bz2 -O /tmp/t.tar.bz2 \
    && mkdir -p /usr/local/arm-4.8.3 && tar -xjf /tmp/t.tar.bz2 -C /usr/local/arm-4.8.3 --strip-components=1 && rm /tmp/t.tar.bz2
RUN wget -q https://bootstrap.pypa.io/pip/2.7/get-pip.py -O /tmp/get-pip.py && python2.7 /tmp/get-pip.py \
    && python2.7 -m pip install --no-cache-dir numpy==1.16.6 && rm /tmp/get-pip.py \
    && ln -s /usr/bin/python2.7 /usr/local/bin/python
