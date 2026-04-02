#!/bin/bash
# SwarmAgent 一键部署脚本
# 用法：bash deploy.sh

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly CONFIG_SRC="$SCRIPT_DIR/config/openclaw.json"
readonly CONFIG_DST="$HOME/.openclaw/openclaw.json"

# 颜色输出
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查前置条件
check_prerequisites() {
    log_info "检查前置条件..."
    
    # 检查 OpenClaw
    if ! command -v openclaw &> /dev/null; then
        log_error "OpenClaw 未安装，请先运行：npm install -g openclaw"
        exit 1
    fi
    
    # 检查 Node.js
    if ! command -v node &> /dev/null; then
        log_error "Node.js 未安装"
        exit 1
    fi
    
    local node_version=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$node_version" -lt 20 ]; then
        log_error "Node.js 版本过低，需要 v20+ (当前：$(node --version))"
        exit 1
    fi
    
    log_info "前置检查通过"
}

# 备份现有配置
backup_config() {
    if [ -f "$CONFIG_DST" ]; then
        log_warn "发现现有配置文件，创建备份..."
        cp "$CONFIG_DST" "${CONFIG_DST}.bak.$(date +%Y%m%d%H%M%S)"
    fi
}

# 创建 Agents
create_agents() {
    log_info "创建 Agent 工作空间..."
    
    # Supervisor
    log_info "创建 Supervisor Agent..."
    openclaw agents add supervisor \
        --model modelstudio/qwen3.5-plus \
        --workspace "$SCRIPT_DIR/src/supervisor" || log_warn "Supervisor 可能已存在"
    
    # Researcher
    log_info "创建 Researcher Agent..."
    openclaw agents add researcher \
        --model modelstudio/glm-4.7 \
        --workspace "$SCRIPT_DIR/src/researcher" || log_warn "Researcher 可能已存在"
    
    # Writer
    log_info "创建 Writer Agent..."
    openclaw agents add writer \
        --model modelstudio/qwen3.5-plus \
        --workspace "$SCRIPT_DIR/src/writer" || log_warn "Writer 可能已存在"
    
    # Coder
    log_info "创建 Coder Agent..."
    openclaw agents add coder \
        --model modelstudio/qwen3-coder-plus \
        --workspace "$SCRIPT_DIR/src/coder" || log_warn "Coder 可能已存在"
    
    log_info "Agent 创建完成"
}

# 配置模型凭证
setup_auth() {
    log_info "配置模型凭证..."
    
    local auth_dir="$HOME/.openclaw/agents/main/agent"
    mkdir -p "$auth_dir"
    
    # 检查是否已有凭证
    if [ -f "$auth_dir/auth-profiles.json" ]; then
        log_warn "已存在 auth-profiles.json，跳过"
        return 0
    fi
    
    # 从其他 agent 目录复制（如果存在）
    for agent_dir in "$HOME/.openclaw/agents"/*/agent; do
        if [ -f "$agent_dir/auth-profiles.json" ] && [ "$agent_dir" != "$auth_dir" ]; then
            log_info "从 $agent_dir 复制凭证..."
            cp "$agent_dir/auth-profiles.json" "$auth_dir/"
            return 0
        fi
    done
    
    # 创建模板
    cat > "$auth_dir/auth-profiles.json" << 'EOF'
{
  "profiles": [
    {
      "name": "default",
      "provider": "modelstudio",
      "mode": "api_key",
      "apiKey": "YOUR_MODELSTUDIO_API_KEY"
    }
  ]
}
EOF
    
    log_warn "请编辑 $auth_dir/auth-profiles.json 填入你的 API Key"
}

# 复制配置
copy_config() {
    log_info "复制配置文件..."
    
    # 合并配置（保留现有频道配置）
    if [ -f "$CONFIG_DST" ]; then
        log_warn "手动合并配置更安全，请编辑 $CONFIG_DST 添加 agents 和 bindings 配置"
        log_info "参考配置：$CONFIG_SRC"
    else
        cp "$CONFIG_SRC" "$CONFIG_DST"
        log_info "配置已复制到 $CONFIG_DST"
    fi
}

# 创建 HEARTBEAT.md 模板
create_heartbeat_template() {
    log_info "创建 HEARTBEAT.md 模板..."
    
    for agent_dir in "$SCRIPT_DIR/src"/*; do
        local heartbeat_file="$agent_dir/HEARTBEAT.md"
        if [ ! -f "$heartbeat_file" ]; then
            cat > "$heartbeat_file" << 'EOF'
# HEARTBEAT.md

# 心跳检查配置
# 取消注释以启用定期检查

# - [ ] 检查未读消息
# - [ ] 检查即将到期的任务
# - [ ] 系统状态检查

# 如无任务，保持文件为空或仅包含注释
EOF
        fi
    done
    
    log_info "HEARTBEAT.md 模板创建完成"
}

# 验证部署
verify_deployment() {
    log_info "验证部署..."
    
    # 检查 Agent
    echo ""
    log_info "已安装的 Agent:"
    openclaw agents list
    
    # 检查配置
    echo ""
    log_info "验证配置..."
    openclaw config validate || log_warn "配置验证失败，请检查"
    
    # 检查 Gateway 状态
    echo ""
    log_info "Gateway 状态:"
    openclaw gateway status || log_warn "Gateway 未运行"
}

# 主函数
main() {
    echo "========================================"
    echo "  SwarmAgent 蜂群系统一键部署"
    echo "========================================"
    echo ""
    
    check_prerequisites
    backup_config
    create_agents
    setup_auth
    copy_config
    create_heartbeat_template
    
    echo ""
    echo "========================================"
    verify_deployment
    echo ""
    echo "========================================"
    echo -e "${GREEN}部署完成！${NC}"
    echo ""
    echo "下一步:"
    echo "1. 编辑 ~/.openclaw/agents/main/agent/auth-profiles.json 填入 API Key"
    echo "2. 编辑 ~/.openclaw/openclaw.json 配置频道和路由"
    echo "3. 运行：openclaw gateway restart"
    echo "4. 测试：openclaw agents list --bindings"
    echo ""
}

main "$@"
