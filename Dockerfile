FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        bash coreutils grep findutils less procps \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -d /home/student -s /bin/bash student
WORKDIR /home/student

CMD ["sleep", "infinity"]
