FROM ubuntu:24.04

RUN export DEBIAN_FRONTEND=noninteractive \
    && apt update \
    && apt install --yes xinetd vim-nox bash-completion net-tools locales python3 python3-requests \
    && localedef -i de_DE -c -f UTF-8 -A /usr/share/locale/locale.alias de_DE.UTF-8 \
    && echo "[ -f /etc/bash_completion ] && . /etc/bash_completion" >> /etc/bash.bashrc 

ENV LANG de_DE.UTF-8

ENTRYPOINT [ "xinetd", "-dontfork" ]