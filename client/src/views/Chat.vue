<template>
  <div class="chat-container">
    <div class="chat-header">
      <span>智能问答助手</span>
      <el-button text @click="startNewChat">
        <el-icon><Plus /></el-icon>
        新对话
      </el-button>
    </div>
    
    <div ref="messagesRef" class="chat-messages">
      <div v-if="messages.length === 0" class="empty-chat">
        <el-empty description="开始提问吧，我会尽力为您解答">
          <template #image>
            <el-icon :size="80" color="#c0c4cc"><ChatDotRound /></el-icon>
          </template>
        </el-empty>
      </div>
      
      <div
        v-for="(msg, index) in messages"
        :key="index"
        :class="['message', msg.role]"
      >
        <div class="message-content" v-html="formatContent(msg.content)"></div>
        <div v-if="msg.role === 'assistant' && msg.sources && msg.sources.length" class="source-docs">
          <div class="source-title">参考来源：</div>
          <span
            v-for="(source, sIndex) in msg.sources"
            :key="sIndex"
            class="source-item"
          >
            {{ source.title }}
          </span>
        </div>
        <div class="message-time">{{ msg.time }}</div>
      </div>
      
      <div v-if="isLoading" class="message assistant">
        <div class="typing-indicator">
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>
    </div>
    
    <div class="chat-input">
      <el-input
        v-model="inputQuestion"
        type="textarea"
        :rows="2"
        placeholder="请输入您的问题..."
        @keydown.enter.ctrl="handleSubmit"
      />
      <el-button type="primary" :loading="isLoading" @click="handleSubmit">
        <el-icon><Promotion /></el-icon>
        发送
      </el-button>
    </div>
  </div>
</template>

<script setup>
/**
 * 智能问答页面组件
 * 提供与AI的对话交互功能
 */
import { ref, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { chatApi } from '@/api/chat'

const messagesRef = ref(null)
const messages = ref([])
const inputQuestion = ref('')
const isLoading = ref(false)
const sessionId = ref('')

/**
 * 格式化消息内容
 */
function formatContent(content) {
  return content.replace(/\n/g, '<br>')
}

/**
 * 获取当前时间字符串
 */
function getCurrentTime() {
  const now = new Date()
  return now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

/**
 * 滚动到底部
 */
function scrollToBottom() {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

/**
 * 开始新对话
 */
function startNewChat() {
  messages.value = []
  sessionId.value = ''
  ElMessage.success('已开始新对话')
}

/**
 * 提交问题
 */
async function handleSubmit() {
  const question = inputQuestion.value.trim()
  if (!question) {
    ElMessage.warning('请输入问题')
    return
  }
  
  if (isLoading.value) return
  
  messages.value.push({
    role: 'user',
    content: question,
    time: getCurrentTime()
  })
  
  inputQuestion.value = ''
  scrollToBottom()
  
  isLoading.value = true
  
  try {
    const res = await chatApi.query(question, sessionId.value)
    
    if (res.code === 200) {
      sessionId.value = res.data.session_id
      
      messages.value.push({
        role: 'assistant',
        content: res.data.answer,
        sources: res.data.source_docs,
        time: getCurrentTime()
      })
    } else {
      messages.value.push({
        role: 'assistant',
        content: `抱歉，出现错误：${res.message}`,
        time: getCurrentTime()
      })
    }
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，服务暂时不可用，请稍后重试',
      time: getCurrentTime()
    })
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.empty-chat {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.chat-input {
  .el-textarea {
    flex: 1;
  }
}
</style>
