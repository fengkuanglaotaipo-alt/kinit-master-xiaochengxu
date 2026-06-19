<script setup lang="ts">
import { ref } from 'vue'
import Finance from './components/Finance.vue'
import { ElTabs, ElTabPane } from 'element-plus'
import User from './components/User.vue'
import { ContentWrap } from '@/components/ContentWrap'

defineOptions({
  name: 'DashboardAnalysis'
})

const activeName = ref('user')
</script>

<template>
  <ContentWrap>
    <ElTabs v-model="activeName">
      <ElTabPane label="监管概览" name="finance" :lazy="true">
        <Finance />
      </ElTabPane>
      <ElTabPane label="群众反馈" name="user" :lazy="true">
        <User />
      </ElTabPane>
    </ElTabs>
  </ContentWrap>
</template>

<style scoped></style>
