<template>
  <div class="documents-page">
    <div class="search-form">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="文档标题"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchForm.category_id" placeholder="全部" clearable>
            <el-option
              v-for="cat in categories"
              :key="cat.id"
              :label="cat.name"
              :value="cat.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="处理中" :value="0" />
            <el-option label="已完成" :value="1" />
            <el-option label="处理失败" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <div class="data-table">
      <div class="table-header">
        <el-upload
          ref="uploadRef"
          :action="uploadUrl"
          :headers="uploadHeaders"
          :data="uploadData"
          :before-upload="beforeUpload"
          :on-success="handleUploadSuccess"
          :on-error="handleUploadError"
          :show-file-list="false"
          accept=".txt,.pdf,.doc,.docx,.md"
        >
          <el-button type="primary">
            <el-icon><Upload /></el-icon>
            上传文档
          </el-button>
        </el-upload>
        
        <el-select v-model="uploadData.category_id" placeholder="选择分类" style="margin-left: 12px; width: 150px">
          <el-option
            v-for="cat in categories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          />
        </el-select>
      </div>
      
      <el-table :data="documents" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="文档标题" min-width="200" />
        <el-table-column prop="category_name" label="分类" width="120" />
        <el-table-column prop="file_type" label="类型" width="80" />
        <el-table-column label="大小" width="100">
          <template #default="{ row }">
            {{ formatFileSize(row.file_size) }}
          </template>
        </el-table-column>
        <el-table-column prop="chunk_count" label="分块数" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusMap[row.status]?.type">
              {{ statusMap[row.status]?.label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="uploader_name" label="上传者" width="100" />
        <el-table-column prop="create_time" label="上传时间" width="180" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button text type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadDocuments"
          @current-change="loadDocuments"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * 文档管理页面组件
 */
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { documentApi } from '@/api/document'

const loading = ref(false)
const documents = ref([])
const categories = ref([])
const uploadRef = ref(null)

const searchForm = reactive({
  keyword: '',
  category_id: null,
  status: null
})

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

const uploadData = reactive({
  category_id: null
})

const uploadUrl = '/api/document/upload'
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const statusMap = {
  0: { label: '处理中', type: 'warning' },
  1: { label: '已完成', type: 'success' },
  2: { label: '处理失败', type: 'danger' }
}

function formatFileSize(bytes) {
  if (!bytes) return '-'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

async function loadDocuments() {
  loading.value = true
  try {
    const res = await documentApi.getList({
      ...searchForm,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    if (res.code === 200) {
      documents.value = res.data.documents
      pagination.total = res.data.total
    }
  } catch (error) {
    console.error('加载文档列表失败', error)
  } finally {
    loading.value = false
  }
}

async function loadCategories() {
  try {
    const res = await documentApi.getCategories()
    if (res.code === 200) {
      categories.value = res.data.categories
    }
  } catch (error) {
    console.error('加载分类列表失败', error)
  }
}

function handleSearch() {
  pagination.page = 1
  loadDocuments()
}

function handleReset() {
  searchForm.keyword = ''
  searchForm.category_id = null
  searchForm.status = null
  pagination.page = 1
  loadDocuments()
}

function beforeUpload(file) {
  const allowedTypes = ['txt', 'pdf', 'doc', 'docx', 'md']
  const ext = file.name.split('.').pop().toLowerCase()
  if (!allowedTypes.includes(ext)) {
    ElMessage.error('不支持的文件类型')
    return false
  }
  if (file.size > 16 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过16MB')
    return false
  }
  return true
}

function handleUploadSuccess(response) {
  if (response.code === 200) {
    ElMessage.success('上传成功')
    loadDocuments()
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}

function handleUploadError() {
  ElMessage.error('上传失败')
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定要删除文档 "${row.title}" 吗？`, '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const res = await documentApi.delete(row.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      loadDocuments()
    } else {
      ElMessage.error(res.message)
    }
  } catch (e) {}
}

onMounted(() => {
  loadDocuments()
  loadCategories()
})
</script>

<style scoped>
.table-header {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
}
</style>
