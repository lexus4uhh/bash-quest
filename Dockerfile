FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        bash coreutils grep findutils less procps \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -d /home/student -s /bin/bash student
WORKDIR /home/student

# UTF-8 locale: without it grep -i breaks on cyrillic
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8

CMD ["sleep", "infinity"]
