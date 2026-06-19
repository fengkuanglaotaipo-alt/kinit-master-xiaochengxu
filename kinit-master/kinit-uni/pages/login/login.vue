<template>
  <view class="normal-login-container">
    <view class="logo-content align-center justify-center flex">
      <image v-if="logo" style="width: 100rpx; height: 100rpx" :src="logoImage" mode="widthFix">
      </image>
      <text class="title">{{ title }}</text>
    </view>
    <view class="login-form-content">
      <view class="role-tabs">
        <view
          v-for="item in loginModes"
          :key="item.value"
          class="role-tab"
          :class="{ active: loginMode === item.value }"
          @click="switchLoginMode(item.value)"
        >
          {{ item.label }}
        </view>
      </view>
      <view class="role-tip">{{ currentModeTip }}</view>
      <view class="input-item flex align-center">
        <view class="iconfont icon-user icon"></view>
        <input
          v-model="loginForm.telephone"
          class="input"
          type="text"
          placeholder="请输入手机号"
          maxlength="30"
        />
      </view>
      <view class="input-item flex align-center">
        <view class="iconfont icon-password icon"></view>
        <input
          v-model="loginForm.password"
          type="password"
          class="input"
          placeholder="请输入密码"
          maxlength="20"
        />
      </view>
      <view class="action-btn">
        <!-- <button @click="handleLogin" class="login-btn cu-btn block bg-blue lg round">登录</button> -->
        <u-button type="primary" :text="loginButtonText" shape="circle" @click="handleLogin"></u-button>
      </view>
			
			<view class="xieyi flex justify-start">
				<zb-tooltip :visible.sync="tooltipVisible" content="请阅读并同意" placement="top" ref="tooltip" >
					<view>
						<!-- <text class="text-grey1">等内容</text> -->
						<u-checkbox-group v-model="isAgrement" shape="circle" @change="checkboxChange">
							<u-checkbox></u-checkbox>
						</u-checkbox-group>
					</view>
				</zb-tooltip>
			  <view>
			  	<text class="text-grey1">允许我们在必要场景下，合理使用您的个人信息，且阅读并同意</text>
			  	<text class="text-blue" @click="handleUserAgrement">《用户协议》、</text>
			  	<text class="text-blue" @click="handlePrivacy">《隐私协议》、</text>
			  	<text class="text-grey1">等内容</text>
			  </view>
			</view>
    </view>

    <!-- <view class="footer text-center">
      <u-button
			  v-if="isAgrement"
        type="primary"
        text="微信一键登录"
        shape="circle"
        open-type="getPhoneNumber"
        @getphonenumber="wxLogin"
      ></u-button>
			<u-button
			  v-else
			  type="primary"
			  text="微信一键登录"
			  shape="circle"
				@click="wxLogin"
			></u-button>
    </view> -->
  </view>
</template>

<script>
import { wxLoginMixins } from '@/common/mixins/auth.js'

export default {
  mixins: [wxLoginMixins],
  data() {
    return {
      loginForm: {
        telephone: '15020221010',
        password: 'kinit2022'
      },
      loginMode: 'admin',
      loginModes: [
        {
          label: '管理员登录',
          value: 'admin',
          telephone: '15020221010',
          password: 'kinit2022',
          tip: '进入摊位管理、监管工单、数据概览和移动大屏'
        },
        {
          label: '普通用户登录',
          value: 'user',
          telephone: '15020240125',
          password: 'test',
          tip: '提交反馈、查看我的反馈和摊位档案'
        }
      ],
			isAgrement: false,
			tooltipVisible: false
    }
  },
  computed: {
    title() {
      return this.$store.state.app.title
    },
    logo() {
      return this.$store.state.app.logo
    },
    logoImage() {
      return this.$store.state.app.logoImage
    },
    privacy() {
      return this.$store.state.app.privacy
    },
    agreement() {
      return this.$store.state.app.agreement
    },
    isResetPassword() {
      return this.$store.state.auth.isResetPassword
    },
    currentModeTip() {
      const mode = this.loginModes.find((item) => item.value === this.loginMode)
      return mode ? mode.tip : ''
    },
    loginButtonText() {
      return this.loginMode === 'admin' ? '管理员登录' : '普通用户登录'
    }
  },
  methods: {
    switchLoginMode(value) {
      const mode = this.loginModes.find((item) => item.value === value)
      if (!mode) return
      this.loginMode = value
      this.loginForm.telephone = mode.telephone
      this.loginForm.password = mode.password
    },
    // 隐私政策
    handlePrivacy() {
      const title = '隐私政策'
      this.$tab.navigateTo(`/pages/common/webview/index?title=${title}&url=${this.privacy}`)
    },
    // 用户协议
    handleUserAgrement() {
      const title = '用户协议'
      this.$tab.navigateTo(`/pages/common/webview/index?title=${title}&url=${this.agreement}`)
    },
    // 登录方法
    async handleLogin() {
			if (this.isAgrement) {
				if (this.loginForm.telephone === '') {
				  this.$modal.msgError('请输入您的手机号')
				} else if (this.loginForm.password === '') {
				  this.$modal.msgError('请输入您的密码')
				} else {
				  this.$modal.loading('正在登录中...')
				  this.pwdLogin()
				}
			} else {
				this.tooltipVisible = true
			}
    },
    // 密码登录
    async pwdLogin() {
      const loginPayload = Object.assign({}, this.loginForm, {
        loginRole: this.loginMode
      })
      this.$store.dispatch('auth/Login', loginPayload).then(() => {
        this.$store.dispatch('auth/GetInfo').then(() => {
          this.$modal.closeLoading()
          this.loginSuccess()
        })
      })
    },
    // 登录成功后，处理函数
    loginSuccess() {
      if (this.isResetPassword) {
        this.$tab.reLaunch('/pages/index')
      } else {
        this.$tab.reLaunch('/pages/mine/pwd/index')
      }
    },
    // 微信一键登录
    wxLogin(detail) {
			if (this.isAgrement) {
				this.onGetPhoneNumber(detail).then((res) => {
				  this.loginSuccess()
				})
			} else {
				this.tooltipVisible = true
			}
    },
		// 用户协议事件监听
		checkboxChange() {
			this.isAgrement = !this.isAgrement
			this.tooltipClose()
		},
		// 关闭提示
		tooltipClose() {
			this.tooltipVisible = false
		}
  }
}
</script>

<style lang="scss">
page {
  background-color: #ffffff;
}

.normal-login-container {
  width: 100%;
  height: 100vh;
  position: relative;

  .logo-content {
    width: 100%;
    font-size: 21px;
    text-align: center;
    padding-top: 15%;

    image {
      border-radius: 4px;
    }

    .title {
      margin-left: 10px;
    }
  }

  .login-form-content {
    // text-align: center;
    margin: 20px auto;
    margin-top: 15%;
    width: 80%;

    .role-tabs {
      display: flex;
      padding: 6rpx;
      margin-bottom: 16rpx;
      border-radius: 44rpx;
      background: #f5f6f7;
    }

    .role-tab {
      flex: 1;
      height: 70rpx;
      line-height: 70rpx;
      text-align: center;
      border-radius: 38rpx;
      font-size: 27rpx;
      color: #667085;
    }

    .role-tab.active {
      color: #fff;
      background: #3c7cff;
      box-shadow: 0 8rpx 18rpx rgba(60, 124, 255, 0.24);
    }

    .role-tip {
      margin: 0 8rpx 24rpx;
      color: #7a8599;
      font-size: 24rpx;
      line-height: 1.5;
    }

    .input-item {
      margin: 20px auto;
      background-color: #f5f6f7;
      height: 45px;
      border-radius: 20px;

      .icon {
        font-size: 38rpx;
        margin-left: 10px;
        color: #999;
      }

      .input {
        width: 100%;
        font-size: 14px;
        line-height: 20px;
        text-align: left;
        padding-left: 15px;
      }
    }

    .login-btn {
      margin-top: 40px;
      height: 45px;
    }

    .xieyi {
      color: #333;
      margin-top: 20px;
    }
  }

  .easyinput {
    width: 100%;
  }

  .footer {
    margin: 20px auto;
    width: 80%;
    position: absolute;
    bottom: 30px;
    left: 10%;
  }
}

.login-code-img {
  height: 45px;
}
</style>
