import os
import json
import yaml
import sys
from getpass import getuser
import requests
import psutil
from time import sleep
import shutil # 新增导入 shutil 模块，用于文件复制

clash_config='/data/data/com.termux/files/home/.config/clash/config.yaml'
# Linux用户无需修改, Termux用户请填写: /data/data/com.termux/files/home/.config/clash/config.yaml

self_config='/data/data/com.termux/files/home/clash_config/'
# 此为存放clash配置及用户数据的路径, 请在最后加/

start_clash='clash'
# 此为启动clash的指令, Linux用户请填写clash内核可执行文件的绝对路径

editor='vim'
# 编辑配置文件时使用的编辑器

raw_number=3
# 此为一行输出的信息长度, Termux用户可改为3

# 美观输出列表
def list_print(raw_list):
        for element in range(len(raw_list)):
                print(str(element)+'. '+str(raw_list[element]),end=' │ ') if (element+1)%raw_number!=0 else print(str(element)+'. '+str(raw_list[element])+' │\n')
        print("\n")

# 输出报错的同时退出程序
def error(reason):
        print('由于%s, 请自行修复后重启程序.'%reason)
        sys.exit()

# 地址类
class link:
        # 添加配置
        def add(url,name):
                if not url.startswith('http'):
                        error('配置地址无效')
                print('正在获取...')
                try:
                        # 使用 requests 替代 wget，有更好的错误处理
                        response = requests.get(url, timeout=10)
                        response.raise_for_status() # 如果请求失败则引发异常
                        with open(f"{self_config}config/{name}", 'w') as f:
                                f.write(response.text)

                        with open(self_config+'data.json','r')as file:
                                old_data=json.loads(file.read())
                                one_data={'name':name,'url':url}
                                old_data.append(one_data)
                        with open(self_config+'data.json','w')as file:
                                file.write(json.dumps(old_data,ensure_ascii=False, indent=4))
                        config.info(name)
                except requests.exceptions.RequestException as e:
                        print(f'添加失败! 错误: {e}')
                        config.delete([name]) # 清理失败的添加
                        sys.exit()
                except Exception as e:
                        print(f'添加失败! 未知错误: {e}')
                        config.delete([name])
                        sys.exit()

        # 通过配置名获取配置地址
        def get_url(data,name):
                for one_data in data:
                        if one_data['name']==name:
                                return one_data['url']
                        else:
                                pass

# 配置类
class config:
        # --- 新增方法: 从本地文件添加配置 ---
        def add_local(path, name):
                if not os.path.exists(path):
                        print('添加失败! 文件路径 %s 不存在.'%path)
                        return

                print('正在从本地文件添加...')
                try:
                        # 使用 shutil.copy 复制文件
                        shutil.copy(path, f"{self_config}config/{name}")

                        with open(self_config+'data.json','r')as file:
                                old_data=json.loads(file.read())
                        # 将原始路径存入 'url' 字段，以便追踪和更新
                        one_data={'name':name,'url':os.path.abspath(path)} # 存储绝对路径
                        old_data.append(one_data)
                        with open(self_config+'data.json','w')as file:
                                file.write(json.dumps(old_data,ensure_ascii=False, indent=4))
                        config.info(name)
                except Exception as e:
                        print(f'从本地文件添加失败! 错误: {e}')
                        config.delete([name]) # 清理失败的添加
                        sys.exit()

        # 更新配置
        def update(name_list):
                with open(self_config+'data.json','r')as file:
                        data=json.loads(file.read())
                for name in name_list:
                        url=link.get_url(data,name)
                        print('正在更新配置 %s ...'%name)
                        # --- 修改: 判断是URL还是本地路径 ---
                        if url.startswith('http'):
                                try:
                                        response = requests.get(url, timeout=10)
                                        response.raise_for_status()
                                        with open(f"{self_config}config/{name}", 'w') as f:
                                                f.write(response.text)
                                        print(f'配置 {name} 已从URL更新。')
                                except requests.exceptions.RequestException as e:
                                        print(f'配置 {name} 更新失败, 错误: {e}, 已跳过。')
                        # 如果是本地文件，则从原始路径重新复制
                        elif os.path.exists(url):
                                try:
                                        shutil.copy(url, f"{self_config}config/{name}")
                                        print(f'配置 {name} 已从本地文件 {url} 重新加载。')
                                except Exception as e:
                                        print(f'配置 {name} 从本地文件更新失败, 错误: {e}, 已跳过。')
                        else:
                                print(f'配置 {name} 的源地址 {url} 无效, 已跳过。')


        # 删除配置
        def delete(name_list):
                with open(self_config+'data.json','r')as file:
                        old_data=json.loads(file.read())
                # 创建一个新列表来存储要保留的数据
                new_data = [d for d in old_data if d['name'] not in name_list]

                for name in name_list:
                        config_path = os.path.join(self_config, 'config', name)
                        if os.path.exists(config_path):
                                os.remove(config_path)

                with open(self_config+'data.json','w')as file:
                        file.write(json.dumps(new_data,ensure_ascii=False, indent=4))

        # 重命名配置
        def rename(old_name,new_name):
                os.system('mv %s/config/%s %s/config/%s'%(self_config,old_name,self_config,new_name))
                with open(self_config+'data.json','r')as file:
                        old_data=json.loads(file.read())
                        for data in old_data:
                                if data['name']==old_name:
                                        data['name']=new_name
                with open(self_config+'data.json','w')as file:
                        file.write(json.dumps(old_data,ensure_ascii=False, indent=4))
        # 配置信息
        def info(name):
                config_file_path = f"{self_config}config/{name}"
                if not os.path.exists(config_file_path):
                        print(f"配置文件 {name} 不存在。")
                        return None # 返回None表示失败

                with open(config_file_path,'r')as file:
                        try:
                                all_data=yaml.load(file,Loader=yaml.FullLoader)
                                if all_data is None: # 处理空文件的情况
                                        error(f"配置文件 {name} 是空的或格式不正确")
                        except Exception as e:
                                error('配置文件 %s 不符合yaml规则, 错误: %s'%(name, e))

                # 使用 .get() 方法安全地访问字典键
                ipv6='是' if all_data.get('ipv6') else '否'
                allow_lan='是' if all_data.get('allow-lan') else '否'

                url = "本地文件" # 默认值
                try:
                        with open(self_config+'data.json','r')as file:
                                for a_data in json.loads(file.read()):
                                        if a_data['name']==name:
                                                url=a_data['url']
                except (FileNotFoundError, json.JSONDecodeError):
                        pass # 如果 data.json 不存在或为空，则忽略

                info={
                        '名称':name,
                        '来源':url,
                        'socks端口':all_data.get('socks-port', '未设置'),
                        'http端口':all_data.get('port', '未设置'),
                        '混合端口':all_data.get('mixed-port', '未设置'),
                        '模式':all_data.get('mode', '未设置'),
                        '外部控制端口':all_data.get('external-controller', '未设置'),
                        '节点个数':len(all_data.get('proxies', [])),
                        '允许局域网':allow_lan,
                        '允许IPV6':ipv6
                }
                os.system('clear')
                print('此配置信息如下:')
                for item in info.items():
                        print(' └─ '+str(item[0])+': %s'%str(item[1]))
                return info
        # 编辑配置
        def edit(name):
                os.system(editor+' %sconfig/%s'%(self_config,name))

# clash类
class clash:
        # 选择配置
        def choose(name):
                os.system('cp %s/config/%s %s'%(self_config,name,clash_config))
                with open('%s.now'%self_config,'w')as file:
                        file.write(name)
                config.info(name)
        # 获取clash进程号
        def get_pid():
                for proc in psutil.process_iter(['pid', 'name']):
                        # 为了更精确匹配，可以检查可执行文件路径
                        if proc.info['name'] == 'clash':
                                return proc.info['pid']
                return None

        # 杀死clash进程
        def kill():
                pid = clash.get_pid()
                if pid:
                        os.system('kill %s'%pid)
                else:
                        print("Clash进程未在运行。")

        # 启动clash
        def start():
                if clash.get_pid() is not None:
                        kill_choice = input('检测到当前clash正在运行, 是否杀死旧进程并启动? (y/n):').lower()
                        if kill_choice == 'y':
                                clash.kill()
                                sleep(1) # 等待进程被完全杀死
                        else:
                                error('clash正在运行')
                try:
                        with open(self_config+'.now','r')as file:
                                name=file.read()
                        info=config.info(name)
                        if info is None:
                                error('读取配置信息失败')

                        os.system('nohup %s > /dev/null 2>&1 &' % start_clash)
                        sleep(1) # 等待clash启动
                        pid = clash.get_pid()
                        if pid:
                                print('\nclash已在后台启动, 进程号: %s'%pid)
                                socks_port = info.get('socks端口', '未设置')
                                http_port = info.get('http端口', '未设置')
                                if http_port != '未设置':
                                        print('终端代理: export http_proxy=http://127.0.0.1:%s; export https_proxy=http://127.0.0.1:%s'%(http_port,http_port))
                                if socks_port != '未设置':
                                        print('Telegram代理: https://t.me/socks?server=127.0.0.1&port=%s\n'%socks_port)
                                print('控制面板: http://yacd.haishan.me/#/ │ http://clash.razord.top/#/proxies')
                        else:
                                print("Clash启动失败, 请检查clash核心或配置文件。")
                except FileNotFoundError:
                        error('未选择配置或配置文件不存在')
                except Exception as e:
                        error(f'启动失败: {e}')

# main函数
def main():
        if os.path.exists('nohup.out'):
                os.system('rm nohup.out')
        menu=['添加配置','删除配置','更新配置','重命名配置','编辑配置','当前配置','选择配置','启动','结束进程']

        # 初始化检查，如果目录或文件不存在则创建
        if not os.path.exists(self_config+'config'):
                os.makedirs(self_config+'config')
        if not os.path.exists(self_config+'data.json'):
                with open(self_config+'data.json', 'w') as f:
                        f.write('[]')

        config_dir=os.listdir(self_config+'config')
        os.system(start_clash+' -v')
        if clash.get_pid()!=None:
                print(' └─ clash已启动, 进程号: %s'%clash.get_pid())
        print(' └─ 当前共有%s个配置.\n'%len(config_dir))
        list_print(menu)
        mode=int(input('请输入序号以进行操作:'))
        os.system('clear')
        # --- 修改"添加配置"逻辑 ---
        if mode==0:
                print('已有配置:')
                list_print(config_dir)
                add_choice = input('请选择添加方式:\n 1. 从URL添加\n 2. 从本地文件添加\n请输入序号: ')
                if add_choice == '1':
                        url=input('请输入配置地址URL:')
                        name=input('请为此配置命名:')
                        if name in config_dir:
                                print("错误: 该名称已存在。")
                                return
                        link.add(url,name)
                elif add_choice == '2':
                        local_path=input('请输入本地yaml文件的绝对或相对路径:')
                        name=input('请为此配置命名:')
                        if name in config_dir:
                                print("错误: 该名称已存在。")
                                return
                        config.add_local(local_path, name)
                else:
                        print("无效的选项。")
                        return

                clash.choose(name) if input('\n添加完成! 是否切换为此配置? (y/n):').lower()=='y' else print(' 若要使用此配置, 记得稍后手动切换!')

        # 删除配置
        elif mode==1:
                print('已有配置:')
                list_print(config_dir)
                remove_list=[]
                for a_id in input('请输入要删除的配置前的序号(多个序号用空格分开):').split(' '):
                        try:
                                remove_list.append(config_dir[int(a_id)])
                        except (IndexError, ValueError):
                                print(f"序号 {a_id} 无效，已跳过。")
                if remove_list:
                        config.delete(remove_list)
                        print('\n删除完成!')
                else:
                        print("\n没有有效的删除项。")

        # 更新配置
        elif mode==2:
                print('已有配置:')
                list_print(config_dir)
                update_choice = input('要更新所有配置吗? (y/n), 输入n则手动选择: ').lower()
                update_list = []
                if update_choice == 'y':
                        update_list = config_dir
                else:
                        for a_id in input('请输入要更新的配置前的序号(多个序号用空格分开):').split(' '):
                                try:
                                        update_list.append(config_dir[int(a_id)])
                                except (IndexError, ValueError):
                                        print(f"序号 {a_id} 无效，已跳过。")

                if update_list:
                        config.update(update_list)
                        print('\n更新完成!')
                else:
                        print("\n没有有效的更新项。")

        # 重命名配置
        elif mode==3:
                print('已有配置:')
                list_print(config_dir)
                try:
                        old_name_id = int(input('请输入要重命名的配置前的序号:'))
                        old_name = config_dir[old_name_id]
                        new_name = input('请输入新的名称:')
                        if new_name in config_dir:
                                print("错误: 新的名称已存在。")
                        else:
                                config.rename(old_name, new_name)
                                print('\n重命名完成!')
                except (IndexError, ValueError):
                        print("无效的序号。")
        # 编辑配置
        elif mode==4:
                print('已有配置:')
                list_print(config_dir)
                try:
                        config.edit(config_dir[int(input('请输入要编辑的配置前的序号:'))])
                except (IndexError, ValueError):
                        print("无效的序号。")
        # 输出当前配置信息
        elif mode==5:
                try:
                        with open(self_config+'.now','r')as file:
                                name=file.read()
                        config.info(name)
                except FileNotFoundError:
                        error('未选择配置')
        # 选择配置
        elif mode==6:
                print('已有配置:')
                list_print(config_dir)
                try:
                        clash.choose(config_dir[int(input('请输入要选择的配置前的序号:'))])
                        print('\n切换成功!')
                except (IndexError, ValueError):
                        print("无效的序号。")
        # 启动clash
        elif mode==7:
                clash.start()
        # 杀死clash进程
        elif mode==8:
                clash.kill()
        else:
                pass

if __name__ == '__main__':
    main()