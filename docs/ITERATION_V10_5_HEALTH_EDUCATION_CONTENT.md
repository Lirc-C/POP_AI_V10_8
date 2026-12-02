# V10.5 健康教育实质内容迭代

## 本轮目标
把已经存在的健康教育界面改造成真正可学习的内容中心。

## 内容
- 8 个权威视频/视频入口
- 8 份本地中文配套学习讲义
- 每个视频均绑定 `lesson_url`
- 每份文档均有 `local_url` 与原始来源 `url`
- 健康教育按“认识 POP / 保守管理 / 手术与术后”分层

## 来源
ACOG、AUGS/Voices for PFD、IUGA/Your Pelvic Floor、NHS/CUH、Oxford University Hospitals、NICE、RCOG。

## 版权处理
项目不复制外部视频或受版权保护的全文，只提供原始机构链接，并在本项目内提供基于公开资料整理的中文学习辅助材料。

## 已检查
- backend/app Python compileall：通过
- 16 个本地讲义链接（8 个视频 + 8 个文档）：文件均存在
- 前端 Vite 构建：当前环境未安装 vite，npm install 在当前执行环境超时，因此未声称构建已通过
