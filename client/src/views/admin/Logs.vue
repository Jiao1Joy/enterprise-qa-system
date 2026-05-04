<template>
  <div class="logs-page">
    <div class="search-form">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="操作类型">
          <el-select v-model="searchForm.action" placeholder="全部" clearable>
            <el-option label="登录" value="登录" />
            <el-option label="登出" value="登出" />
            <el-option label="提问" value="提问" />
            <el-option label="上传文档" value="上传文档" />
            <el-option label="删除文档" value="删除文档" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <div class="data-table">
      <el-table :data="logs" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="action" label="操作类型" width="120">
          <template #default="{ row }">
            <el-tag :type="actionTypeMap[row.action]?.type">
              {{ row.action }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="操作描述" min-width="200" />
        <el-table-column prop="ip_address" label="IP地址" width="140" />
        <el-table-column prop="create_time" label="操作时间" width="180" />
      </el-table>
      
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadLogs"
          @current-change="loadLogs"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * 系统日志页面组件
 */
import { ref, reactive, onMounted } from 'vue'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const logs = ref([])

const searchForm = reactive({
  action: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const actionTypeMap = {
  '登录': { type: 'success' },
  '登出': { type: 'info' },
  '提问': { type: 'primary' },
  '上传文档': { type: 'warning' },
  '删除文档': { type: 'danger' }
}

async function loadLogs() {
  loading.value = true
  try {
    const res = await adminApi.getLogs({
      ...searchForm,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    if (res.code === 200) {
      logs.value = res.data.logs
      pagination.total = res.data.total
    }
  } catch (error) {
    console.error('加载日志列表失败', error)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.page = 1
  loadLogs()
}

function handleReset() {
  searchForm.action = ''
  pagination.page = 1
  loadLogs()
}

onMounted(() => {
  loadLogs()
})
</script>
