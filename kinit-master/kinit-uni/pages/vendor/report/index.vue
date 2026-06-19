<template>
  <view class="page">
    <view class="hero">
      <view class="hero-title">问题反馈上报</view>
      <view class="hero-subtitle">选择摊位，提交现场问题和照片</view>
    </view>

    <view class="form-card">
      <view class="field">
        <view class="label">反馈摊位</view>
        <picker :range="stallNames" @change="onStallChange">
          <view class="picker-value" :class="{ muted: !form.stall_id }">
            {{ selectedStallName || '请选择摊位' }}
          </view>
        </picker>
      </view>

      <view class="field">
        <view class="label">问题类型</view>
        <picker :range="typeNames" @change="onTypeChange">
          <view class="picker-value">{{ selectedTypeLabel }}</view>
        </picker>
      </view>

      <view class="field">
        <view class="label">问题描述</view>
        <textarea
          v-model="form.description"
          class="textarea"
          maxlength="300"
          placeholder="请描述问题位置、现象和需要处理的情况"
          placeholder-class="placeholder"
        />
      </view>

      <view class="field">
        <view class="label">现场照片</view>
        <view class="image-list">
          <view v-for="(image, index) in localImages" :key="image" class="image-item">
            <image :src="image" mode="aspectFill" />
            <view class="image-remove" @click="removeImage(index)">×</view>
          </view>
          <view v-if="localImages.length < 3" class="image-add" @click="chooseImage">
            <text>+</text>
            <text>添加照片</text>
          </view>
        </view>
      </view>

      <button class="submit-btn" :loading="submitting" @click="submit">提交反馈</button>
    </view>
  </view>
</template>

<script>
import {
  createVendorFeedback,
  feedbackTypes,
  getVendorStalls,
  uploadVendorFeedbackImage
} from '@/common/request/api/vendor.js'

export default {
  data() {
    return {
      stalls: [],
      typeIndex: 0,
      localImages: [],
      remoteImages: [],
      presetStallId: '',
      submitting: false,
      form: {
        stall_id: '',
        type: feedbackTypes[0].value,
        description: ''
      }
    }
  },
  computed: {
    stallNames() {
      return this.stalls.map((item) => `${item.name} · ${item.address}`)
    },
    typeNames() {
      return feedbackTypes.map((item) => item.label)
    },
    selectedStallName() {
      const stall = this.stalls.find((item) => item.id === this.form.stall_id)
      return stall ? `${stall.name} · ${stall.address}` : ''
    },
    selectedTypeLabel() {
      return feedbackTypes[this.typeIndex].label
    }
  },
  onLoad(options) {
    this.presetStallId = options && options.stall_id ? Number(options.stall_id) : ''
    this.loadStalls()
  },
  methods: {
    async loadStalls() {
      const res = await getVendorStalls({ page: 1, limit: 100, status: 'active' })
      this.stalls = res.data || []
      if (this.presetStallId && this.stalls.some((item) => item.id === this.presetStallId)) {
        this.form.stall_id = this.presetStallId
      }
    },
    onStallChange(e) {
      const stall = this.stalls[Number(e.detail.value)]
      this.form.stall_id = stall ? stall.id : ''
    },
    onTypeChange(e) {
      this.typeIndex = Number(e.detail.value)
      this.form.type = feedbackTypes[this.typeIndex].value
    },
    chooseImage() {
      uni.chooseImage({
        count: 3 - this.localImages.length,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          this.localImages = this.localImages.concat(res.tempFilePaths)
        }
      })
    },
    removeImage(index) {
      this.localImages.splice(index, 1)
      this.remoteImages.splice(index, 1)
    },
    async uploadImages() {
      const urls = []
      for (const image of this.localImages) {
        const uploaded = await uploadVendorFeedbackImage(image)
        if (uploaded.data && uploaded.data.image_url) {
          urls.push(uploaded.data.image_url)
        }
      }
      return urls
    },
    async submit() {
      if (!this.form.stall_id) {
        this.$modal.showToast('请选择摊位')
        return
      }
      if (!this.form.description.trim()) {
        this.$modal.showToast('请填写问题描述')
        return
      }
      this.submitting = true
      try {
        const images = await this.uploadImages()
        await createVendorFeedback({
          stall_id: this.form.stall_id,
          type: this.form.type,
          description: this.form.description.trim(),
          images
        })
        this.$modal.showToast('提交成功')
        setTimeout(() => {
          uni.navigateTo({ url: '/pages/vendor/mine/index' })
        }, 500)
      } finally {
        this.submitting = false
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  padding: 28rpx;
  background: #f5f7fb;
}

.hero {
  padding: 36rpx 30rpx;
  border-radius: 16rpx;
  color: #fff;
  background: linear-gradient(135deg, #2478ff, #15b8a6);
}

.hero-title {
  font-size: 40rpx;
  font-weight: 700;
}

.hero-subtitle {
  margin-top: 12rpx;
  font-size: 26rpx;
  opacity: 0.9;
}

.form-card {
  margin-top: 24rpx;
  padding: 28rpx;
  border-radius: 16rpx;
  background: #fff;
}

.field {
  margin-bottom: 30rpx;
}

.label {
  margin-bottom: 14rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: #172033;
}

.picker-value,
.textarea {
  box-sizing: border-box;
  width: 100%;
  border-radius: 12rpx;
  border: 1rpx solid #e3e8f2;
  background: #f8fafc;
  color: #172033;
}

.picker-value {
  min-height: 86rpx;
  padding: 24rpx;
  font-size: 28rpx;
}

.muted,
.placeholder {
  color: #9aa5b5;
}

.textarea {
  height: 220rpx;
  padding: 22rpx;
  font-size: 28rpx;
}

.image-list {
  display: flex;
  flex-wrap: wrap;
  gap: 18rpx;
}

.image-item,
.image-add {
  position: relative;
  width: 180rpx;
  height: 180rpx;
  border-radius: 12rpx;
  overflow: hidden;
}

.image-item image {
  width: 100%;
  height: 100%;
}

.image-remove {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  width: 36rpx;
  height: 36rpx;
  line-height: 32rpx;
  text-align: center;
  border-radius: 50%;
  color: #fff;
  background: rgba(0, 0, 0, 0.55);
}

.image-add {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  border: 1rpx dashed #b9c3d5;
  color: #6b778c;
  background: #f8fafc;
}

.image-add text:first-child {
  font-size: 54rpx;
  line-height: 1;
}

.submit-btn {
  margin-top: 12rpx;
  border-radius: 44rpx;
  color: #fff;
  background: #2478ff;
}
</style>
