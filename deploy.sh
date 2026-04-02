#!/bin/bash
# SwarmAgent 环境初始化脚本
# 用法：bash deploy.sh [--workspace <路径>]

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="${1:-$SCRIPT_DIR}"

# 颜色输出
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查前置条件
check_prerequisites() {
    log_info "检查前置条件..."

    # Node.js v20+
    if ! command -v node &>/dev/null; then
        log_error "Node.js 未安装，请先安装 Node.js v20+"
        exit 1
    fi
    local node_ver
    node_ver=$(node --version | cut -dv -f2 | cut -d. -f1)
    if [ "$node_ver" -lt 20 ]; then
        log_error "Node.js 版本过低（当前：$(node --version)），需要 v20+"
        exit 1
    fi

    # npx（MCP skills 启动器）
    if ! command -v npx &>/dev/null; then
        log_warn "npx 未找到，正在安装..."
        npm install -g npx
    fi

    log_info "前置检查通过（Node.js $(node --version)）"
}

# 创建目录结构
create_directory_structure() {
    log_info "创建目录结构..."

    mkdir -p "$WORKSPACE_ROOT/sessions"
    mkdir -p "$WORKSPACE_ROOT/data"

    for agent in supervisor researcher writer coder; do
        mkdir -p "$WORKSPACE_ROOT/src/$agent/memory"
        mkdir -p "$WORKSPACE_ROOT/src/$agent/skills"
        # 初始化 HEARTBEAT.md（如不存在）
        local hb="$WORKSPACE_ROOT/src/$agent/HEARTBEAT.md"
        if [ ! -f "$hb" ]; then
            cat > "$hb" << 'EOF'
# HEARTBEAT.md

# 心跳检查配置（取消注释以启用）

# - [ ] 检查未读消息
# - [ ] 检查即将到期的任务（<2 小时）
# - [ ] 系统状态检查
# - [ ] 整理 memory/ 文件

# 静默时段 23:00-08:00：无紧急任务时仅回复 HEARTBEAT_OK

# 如无任务，保持文件为空或仅包含注释
EOF
        fi
    done

    log_info "目录结构已创建"
}

# 创建 .env.example（如不存在）
create_env_example() {
    local env_example="$WORKSPACE_ROOT/.env.example"
    if [ -f "$env_example" ]; then
        log_warn ".env.example 已存在，跳过"
        return 0
    fi

    log_info "创建 .env.example..."
    cat > "$env_example" << 'EOF'
# ==============================
# SwarmAgent 环境变量模板
# 复制此文件为 .env 并填入实际值
# 注意：.env 不要提交到版本控制
# ==============================

# 模型提供商（openai / anthropic / azure / ollama 等）
MODEL_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here
# ANTHROPIC_API_KEY=your_anthropic_api_key_here

# 各 Agent 使用的模型（不填则使用下方默认值）
SUPERVISOR_MODEL=gpt-4o
RESEARCHER_MODEL=gpt-4o-mini
WRITER_MODEL=gpt-4o-mini
CODER_MODEL=gpt-4o

# Skills 配置（可选）
BRAVE_API_KEY=your_brave_api_key_here      # web_search skill
GITHUB_TOKEN=ghp_xxxx                       # github skill

# 系统配置
WORKSPACE_ROOT=/app/work/swarmAgent
TIMEZONE=Asia/Shanghai
DB_PATH=./data/swarm.db

# 会话配置
SESSION_RETENTION=7d
SESSION_BACKEND=file
EOF

    log_info ".env.example 已创建，请复制为 .env 并填入实际值"
}

# 创建 .gitignore（如不存在）
create_gitignore() {
    local gitignore="$WORKSPACE_ROOT/.gitignore"
    if [ -f "$gitignore" ]; then return 0; fi

    cat > "$gitignore" << 'EOF'
# 环境变量（包含敏感信息）
.env

# 会话数据（运行时生成）
sessions/

# 数据库
data/*.db
data/*.db-wal
data/*.db-shm

# Node.js
node_modules/

# Python
__pycache__/
*.pyc
.venv/

# 系统
.DS_Store
Thumbs.db
EOF
    log_info ".gitignore 已创建"
}

# 安装 MCP skills 依赖（预下载缓存）
prefetch_mcp_skills() {
    log_info "预获取 MCP skills（可选，加快首次启动）..."

    local skills=(
        "@modelcontextprotocol/server-filesystem"
        "@modelcontextprotocol/server-fetch"
        "@modelcontextprotocol/server-memory"
    )

    for skill in "${skills[@]}"; do
        log_info "  缓存 $skill..."
        npx -y "$skill" --version 2>/dev/null || true
    done

    log_info "MCP skills 预缓存完成"
}

# 验证配置文件
validate_config() {
    log_info "验证配置文件..."

    # 检查 swarm.json 语法
    if command -v node &>/dev/null; then
        node -e "JSON.parse(require('fs').readFileSync('$WORKSPACE_ROOT/config/swarm.json','utf8'))" \
            && log_info "config/swarm.json 语法正确" \
            || { log_error "config/swarm.json 语法错误"; exit 1; }

        node -e "JSON.parse(require('fs').readFileSync('$WORKSPACE_ROOT/config/skills.json','utf8'))" \
            && log_info "config/skills.json 语法正确" \
            || { log_error "config/skills.json 语法错误"; exit 1; }
    fi
}

# 打印部署摘要
print_summary() {
    echo ""
    echo "========================================"
    echo -e "${GREEN}  SwarmAgent 初始化完成${NC}"
    echo "========================================"
    echo ""
    echo "目录结构:"
    echo "  src/supervisor/     Supervisor Agent"
    echo "  src/researcher/     Researcher Agent"
    echo "  src/writer/         Writer Agent"
    echo "  src/coder/          Coder Agent"
    echo "  sessions/           会话数据（运行时生成）"
    echo "  config/swarm.json   主配置"
    echo "  config/skills.json  MCP Skills 注册表"
    echo ""
    echo "下一步:"
    echo "  1. cp .env.example .env && 编辑 .env 填入 API Key"
    echo "  2. 根据需求调整 config/swarm.json 中的模型配置"
    echo "  3. 接入你的 Agent 框架（参考 docs/deployment.md）"
    echo "  4. 阅读 docs/sessions.md 了解会话干预机制"
    echo "  5. 阅读 docs/streaming.md 了解流式对接"
    echo ""
}

# 主函数
main() {
    echo "========================================"
    echo "  SwarmAgent 蜂群系统初始化"
    echo "========================================"
    echo ""

    check_prerequisites
    create_directory_structure
    create_env_example
    create_gitignore
    validate_config

    # 可选：预缓存 MCP skills（需要网络）
    if [[ "${PREFETCH_SKILLS:-false}" == "true" ]]; then
        prefetch_mcp_skills
    else
        log_info "跳过 MCP skills 预缓存（PREFETCH_SKILLS=true 可启用）"
    fi

    print_summary
}

main "$@"
