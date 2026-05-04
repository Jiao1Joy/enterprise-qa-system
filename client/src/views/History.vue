<template>
  <div class="history-page">
    <div class="page-header">
      <h3 class="page-title">历史记录</h3>
      <el-button type="danger" plain @click="clearAllHistory">
        <el-icon><Delete /></el-icon>
        清空历史
      </el-button>
    </div>
    
    <div class="session-list" v-if="sessions.length > 0">
      <el-card
        v-for="session in sessions"
        :key="session.session_id"
        class="session-card"
        shadow="hover"
        @click="viewSession(session.session_id)"
      >
        <div class="session-info">
          <div class="session-title">{{ session.title }}</div>
          <div class="session-meta">
            <span>{{ session.message_count }} 条消息</span>
            <span>{{ session.last_time }}</span>
          </div>
        </div>
      </el-card>
    </div>
    
    <el-empty v-else description="暂无历史记录" />
    
    <el-dialog
      v-model="dialogVisible"
      title="对话详情"
      width="700px"
      destroy-on-close
    >
      <div class="chat-detail">
        <div
          v-for="(item, index) in sessionMessages"
          :key="index"
          :class="['message-item', item.role]"
        >
          <div class="message-label">
            {{ item.role === 'user' ? '我的问题' : 'AI回答' }}
          </div>
          <div class="message-content">{{ item.content }}</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 历史记录页面组件
 * 显示用户的问答历史
 */
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { chatApi } from '@/api/chat'

const sessions = ref([])
const dialogVisible = ref(false)
const sessionMessages = ref([])

/**
 * 加载会话列表
 */
async function loadSessions() {
  try {
    const res = await chatApi.getSessions()
    if (res.code === 200) {
      sessions.value = res.data.sessions
    }
  } catch (error) {
    console.error('加载会话列表失败', error)
  }
}

/**
 * 查看会话详情
 */
async function viewSession(sessionId) {
  try {
    const res = await chatApi.getHistory({ session_id: sessionId, page_size: 100 })
    if (res.code === 200) {
      sessionMessages.value = []
      const histories = res.data.histories.reverse()
      
      histories.forEach(h => {
        sessionMessages.value.push({
          role: 'user',
          content: h.question
        })
        sessionMessages.value.push({
          role: 'assistant',
          content: h.answer
        })
      })
      
      dialogVisible.value = true
    }
  } catch (error) {
    console.error('加载会话详情失败', error)
  }
}

/**
 * 清空所有历史
 */
async function clearAllHistory() {
  try {
    await ElMessageBox.confirm('确定要清空所有历史记录吗？此操作不可恢复', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    ElMessage.info('功能开发中')
  } catch (e) {
    // 用户取消
  }
}

onMounted(() => {
  loadSessions()
})
</script>

<style scoped>
.session-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.session-card {
  cursor: pointer;
  transition: transform 0.2s;
  
  &:hover {
    transform: translateY(-2px);
  }
}

.session-info {
  .session-title {
    font-size: 15px;
    font-weight: 500;
    margin-bottom: 8px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  
  .session-meta {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #999;
  }
}

.chat-detail {
  max-height: 500px;
  overflow-y: auto;
  
  .message-item {
    margin-bottom: 16px;
    padding: 12px;
    border-radius: 8px;
    
    &.user {
      background: #ecf5ff;
      
      .message-label {
        color: #409eff;
      }
    }
    
    &.assistant {
      background: #f4f4f5;
      
      .message-label {
        color: #67c23a;
      }
    }
    
    .message-label {
      font-size: 12px;
      font-weight: 500;
      margin-bottom: 8px;
    }
    
    .message-content {
      font-size: 14px;
      line-height: 1.6;
      white-space: pre-wrap;
    }
  }
}
</style>
