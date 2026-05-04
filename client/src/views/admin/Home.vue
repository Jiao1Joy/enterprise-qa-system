<template>
  <div class="admin-home">
    <div class="stat-card">
      <div class="stat-header">
        <span class="stat-title">数据概览</span>
        <el-button text @click="loadStatistics">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
      <div class="stat-content">
        <div class="stat-item">
          <div class="stat-value">{{ statistics.total_users }}</div>
          <div class="stat-label">用户总数</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ statistics.total_documents }}</div>
          <div class="stat-label">文档总数</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ statistics.total_questions }}</div>
          <div class="stat-label">问答总数</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ statistics.total_categories }}</div>
          <div class="stat-label">分类数量</div>
        </div>
      </div>
    </div>
    
    <el-row :gutter="20">
      <el-col :span="12">
        <div class="chart-card">
          <div class="chart-title">问答趋势（近7天）</div>
          <div ref="questionsChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="chart-card">
          <div class="chart-title">用户活跃度（近7天）</div>
          <div ref="usersChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>
    
    <el-row :gutter="20">
      <el-col :span="12">
        <div class="chart-card">
          <div class="chart-title">文档分类分布</div>
          <div ref="categoriesChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="stat-card">
          <div class="stat-header">
            <span class="stat-title">今日数据</span>
          </div>
          <div class="stat-content">
            <div class="stat-item">
              <div class="stat-value">{{ statistics.today_questions }}</div>
              <div class="stat-label">今日问答</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ statistics.today_users }}</div>
              <div class="stat-label">今日新增用户</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ statistics.avg_response_time }}s</div>
              <div class="stat-label">平均响应时间</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ statistics.avg_rating }}</div>
              <div class="stat-label">平均评分</div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
/**
 * 管理员首页组件
 * 展示数据统计和图表
 */
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { adminApi } from '@/api/admin'

const questionsChartRef = ref(null)
const usersChartRef = ref(null)
const categoriesChartRef = ref(null)

let questionsChart = null
let usersChart = null
let categoriesChart = null

const statistics = reactive({
  total_users: 0,
  total_documents: 0,
  total_questions: 0,
  total_categories: 0,
  today_questions: 0,
  today_users: 0,
  avg_response_time: 0,
  avg_rating: 0
})

async function loadStatistics() {
  try {
    const res = await adminApi.getStatistics()
    if (res.code === 200) {
      Object.assign(statistics, res.data)
    }
  } catch (error) {
    console.error('加载统计数据失败', error)
  }
}

async function loadQuestionsChart() {
  try {
    const res = await adminApi.getQuestionsChart(7)
    if (res.code === 200) {
      const data = res.data.chart_data
      questionsChart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: {
          type: 'category',
          data: data.map(d => d.date)
        },
        yAxis: { type: 'value' },
        series: [{
          name: '问答数量',
          type: 'line',
          smooth: true,
          data: data.map(d => d.count),
          areaStyle: { opacity: 0.3 },
          itemStyle: { color: '#409eff' }
        }]
      })
    }
  } catch (error) {
    console.error('加载问答趋势图表失败', error)
  }
}

async function loadUsersChart() {
  try {
    const res = await adminApi.getUsersChart(7)
    if (res.code === 200) {
      const data = res.data.chart_data
      usersChart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: {
          type: 'category',
          data: data.map(d => d.date)
        },
        yAxis: { type: 'value' },
        series: [{
          name: '活跃用户',
          type: 'bar',
          data: data.map(d => d.active_users),
          itemStyle: { color: '#67c23a' }
        }]
      })
    }
  } catch (error) {
    console.error('加载用户活跃度图表失败', error)
  }
}

async function loadCategoriesChart() {
  try {
    const res = await adminApi.getCategoriesChart()
    if (res.code === 200) {
      const data = res.data.chart_data.filter(d => d.value > 0)
      categoriesChart.setOption({
        tooltip: { trigger: 'item' },
        legend: { orient: 'vertical', left: 'left' },
        series: [{
          name: '文档数量',
          type: 'pie',
          radius: ['40%', '70%'],
          data: data,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      })
    }
  } catch (error) {
    console.error('加载分类分布图表失败', error)
  }
}

function initCharts() {
  if (questionsChartRef.value) {
    questionsChart = echarts.init(questionsChartRef.value)
  }
  if (usersChartRef.value) {
    usersChart = echarts.init(usersChartRef.value)
  }
  if (categoriesChartRef.value) {
    categoriesChart = echarts.init(categoriesChartRef.value)
  }
}

function handleResize() {
  questionsChart?.resize()
  usersChart?.resize()
  categoriesChart?.resize()
}

onMounted(() => {
  initCharts()
  loadStatistics()
  loadQuestionsChart()
  loadUsersChart()
  loadCategoriesChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  questionsChart?.dispose()
  usersChart?.dispose()
  categoriesChart?.dispose()
})
</script>

<style scoped>
.admin-home {
  .el-row {
    margin-bottom: 20px;
  }
}
</style>
