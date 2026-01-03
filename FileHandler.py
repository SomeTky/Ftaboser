from pathlib import Path

class FileHandler:

    block_size = 1024 * 1024

    @staticmethod
    def split_file(file_path: Path) -> int:
        '''
        切分文件，每个文件块的大小为1024
        '''
        file_size = file_path.stat().st_size
        file_count = (file_size + FileHandler.block_size - 1) // FileHandler.block_size

        # 创建temp目录用于存放分割文件
        FileHandler.make_temp_dir()
        
        with open(file_path, 'rb+') as readfile:
            for index in range(file_count):
                data = readfile.read(FileHandler.block_size)
                new_file_name = Path('temp') / f"{index}.tmp"
                with open(new_file_name, 'wb+') as new_file:
                    new_file.write(data)
        
        return file_count

    @staticmethod
    def merge_file(target_file: Path):
        #合并由split_file函数分割的文件，需要存放在temp文件夹中
        temp_folder = Path('temp')
        if not temp_folder.exists():
            raise Exception("分割文件不存在（temp文件夹不存在）")
        
        if target_file.exists():
            raise Exception(f"{target_file.name}已经存在")

        file_list = sorted(temp_folder.iterdir(), key = lambda x : int(x.stem))
        
        with open(target_file, 'wb+') as write_file:
            for file_name in file_list:
                with open(file_name, 'rb+') as read_file:
                    data = read_file.read(FileHandler.block_size)
                    write_file.write(data)


    @staticmethod
    def make_temp_dir():
        temp_folder = Path('temp')
        # 检测当前是否有temp目录，如果有的话清除其所有文件
        if temp_folder.exists() and temp_folder.is_dir():
            import shutil
            shutil.rmtree(temp_folder)
        temp_folder.mkdir()


