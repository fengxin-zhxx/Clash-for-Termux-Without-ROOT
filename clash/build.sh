TERMUX_PKG_HOMEPAGE=https://github.com/wangtz0607/clash
TERMUX_PKG_DESCRIPTION="A rule-based tunnel in Go"
TERMUX_PKG_LICENSE="GPL-3.0"
TERMUX_PKG_MAINTAINER="@termux"
TERMUX_PKG_VERSION="1.18.0"
TERMUX_PKG_SRCURL="https://github.com/wangtz0607/clash/archive/refs/tags/v${TERMUX_PKG_VERSION}.tar.gz"
TERMUX_PKG_SHA256=1673bb23b641797a714334fab6594f1428ce66f31a2a75fbd5bf6398d3974d70
TERMUX_PKG_DEPENDS="resolv-conf"
TERMUX_PKG_BUILD_IN_SRC=true
TERMUX_PKG_AUTO_UPDATE=true

termux_step_make() {
        termux_setup_golang

        mkdir ./gopath
        export GOPATH="$PWD/gopath"

        GOBUILD=CGO_ENABLED=0 \
                go build \
                        -trimpath \
                        -ldflags "-X 'github.com/wangtz0607/clash/constant.Version=${TERMUX_PKG_VERSION}'
                                                                -X 'github.com/wangtz0607/clash/constant.BuildTime=$(date -u)'
                                                                -w -s -buildid='" \
                        -o "clash.bin" \
                        main.go
}

termux_step_make_install() {
        mv ./clash.bin "${TERMUX_PREFIX}/bin/clash"
}