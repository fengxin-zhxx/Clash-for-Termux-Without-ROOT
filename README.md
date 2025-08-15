## Clash for Termux Without ROOT  在Termux中无ROOT使用Clash

### Use

修改`clash.py` 前若干行的config

```
dpkg -i clash_1.18.0_aarch64.deb
python setup.py
python clash.py 
# follow the instructions 根据提示操作 链接需要返回yaml文件
```

如果使用clash的订阅链接，可先运行`convert.sh`脚本转换为yaml文件

```
[optional] 使用clash订阅链接
convert.sh "subscription 订阅链接" -o test.yaml
python remove_vless.py  # [可选，旧版本clash不支持 VLESS]

python setup.py
python clash.py # 支持输入本地YAML文件
```

### Ref 

[clash_tui](https://github.com/wzk0/clash_tui) 基于clash内核的终端界面  
[Subscription-Converter](https://github.com/l-ning/Subscription-Converter#) 订阅转换脚本  


### Build 

`clash_1.18.0_aarch64.deb` 编译自 `wangtz0607/clash` (`Dreamacro/clash`的备份)   
`clash/build.sh` 修改自 `termux-packages` 的 `disabled-packages/clash/build.sh`  

`clash_1.18.0_aarch64.deb` is compiled from `wangtz0607/clash` (a backup of `Dreamacro/clash`)  
`clash/build.sh` is modified from `termux-packages`'s `disabled-packages/clash/build.sh`

```
[Docker]
git clone https://github.com/termux/termux-packages.git
./scripts/run-docker.sh

mkdir packages/clash/
[copy clash/build.sh into packages/clash/ in docker container]
./build-package.sh -a arm clash

[obtain output/clash_1.18.0_aarch64.deb]
```