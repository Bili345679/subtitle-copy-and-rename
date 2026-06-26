import os, re, shutil

# on_video      保存在视频所在文件夹
# on_subtitle   保存在字幕所在文件夹（新建文件夹）
# on_program    保存在程序所在文件夹（新建文件夹）
sub_save_path_type = "on_video"


def get_folder_info(folder_path, folder_file_type="video"):
    video_extensions = [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"]
    subtitle_extensions = [".srt", ".ass", ".ssa", ".sub", ".vtt"]

    if os.path.isfile(folder_path):
        folder_path = os.path.dirname(folder_path)

    files_list = os.listdir(folder_path)

    path_prefix = os.path.commonprefix(files_list)

    file_episode_dict = {}
    file_suffix_dict = {}
    file_episode_num_dict = {}
    for file in files_list:
        if folder_file_type == "video" and not any(
            file.endswith(ext) for ext in video_extensions
        ):
            continue
        elif folder_file_type == "subtitle" and not any(
            file.endswith(ext) for ext in subtitle_extensions
        ):
            continue

        rest = file[len(path_prefix) :]
        match = re.search(r"^\D*(\d+)", rest)  # 从开头跳过非数字，抓取第一个数字串
        if match:
            episode_str = match.group(1)
            episode_num = int(episode_str)
            file_episode_dict[episode_num] = file
            file_suffix_dict[episode_num] = file[len(path_prefix) + len(episode_str) :]
            file_episode_num_dict[episode_num] = episode_str
        else:
            raise ValueError(
                f"Could not extract episode number from subtitle file: {file}"
            )

    return (
        folder_path,
        path_prefix,
        file_episode_dict,
        file_suffix_dict,
        file_episode_num_dict,
    )


# 选择路径
video_folder_path = input("输入 视频路径 或 视频所在文件夹路径: ")
# video_folder_path = r"J:\Sandbox\Administrator\115\user\current\Downloads\[ReinForce] Kanojo Okarishimasu\[ReinForce] Kanojo Okarishimasu 12 (BDRip 1920x1080 x264 FLAC).mkv"
subtitle_folder_path = input("输入 字幕文件路径 或 字幕所在文件夹路径: ")
# subtitle_folder_path = r"Y:\字幕\github\sub_share-master\subs_list\animation\2020\(2020.7.10)租借女友\BD\桜都字幕组\CHS\[Sakurato.Sub] Kanojo, Okarishimasu - 01 (HEVC-10Bit-2160P AAC).sc.ass"

# 获取视频和字幕文件夹信息
(
    video_folder_path,
    video_path_prefix,
    video_episode_dict,
    video_suffix_dict,
    video_episode_num_dict,
) = get_folder_info(video_folder_path, folder_file_type="video")
(
    subtitle_folder_path,
    subtitle_path_prefix,
    subtitle_episode_dict,
    subtitle_suffix_dict,
    subtitle_episode_num_dict,
) = get_folder_info(subtitle_folder_path, folder_file_type="subtitle")

# 进行复制操作
for episode_num, video_file in video_episode_dict.items():
    if episode_num in subtitle_episode_dict:
        subtitle_file = subtitle_episode_dict[episode_num]
        old_subtitle_path = os.path.join(subtitle_folder_path, subtitle_file)

        # 根据保存路径类型决定保存位置
        if sub_save_path_type == "on_video":
            save_path = video_folder_path
        elif sub_save_path_type == "on_subtitle":
            save_path = os.path.join(subtitle_folder_path, video_path_prefix.strip())
        elif sub_save_path_type == "on_program":
            save_path = os.path.join("./sub_save_path", video_path_prefix.strip())

        episode_num_str = video_episode_num_dict[episode_num]
        subtitle_suffix = os.path.splitext(video_suffix_dict[episode_num])[0]

        # 处理字幕文件类型后缀，确保正确拼接
        if os.path.splitext(subtitle_file)[0][-3] == ".":
            # 包含语言信息
            subtitle_file_type_suffix = (
                os.path.splitext(subtitle_file)[0][-3:]
                + os.path.splitext(subtitle_file)[1]
            )
        else:
            subtitle_file_type_suffix = os.path.splitext(subtitle_file)[1]

        new_subtitle_name = (
            video_path_prefix
            + episode_num_str
            + subtitle_suffix
            + subtitle_file_type_suffix
        )
        new_subtitle_path = os.path.join(save_path, new_subtitle_name)

        print(f"复制文件:\n\t{old_subtitle_path}\n->\n\t{new_subtitle_path}")

        if os.path.exists(new_subtitle_path):
            print(f"文件已存在: {new_subtitle_path}. 跳过以避免覆盖.")
            continue

        new_subtitle_dir = os.path.dirname(new_subtitle_path)

        if not os.path.exists(new_subtitle_dir):
            os.makedirs(new_subtitle_dir)

        shutil.copy2(old_subtitle_path, new_subtitle_path)
    else:
        print(f"没有找到匹配的字幕文件: 集数 {episode_num}")
