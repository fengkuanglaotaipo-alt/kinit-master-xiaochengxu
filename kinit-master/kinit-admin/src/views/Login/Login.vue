<script setup lang="ts">
import { LoginForm, TelephoneCodeForm } from './components'
import { useDesign } from '@/hooks/web/useDesign'
import { ref } from 'vue'
import { ElButton, ElScrollbar } from 'element-plus'
import { computed } from 'vue'
import { Icon } from '@/components/Icon'

const { getPrefixCls } = useDesign()

const prefixCls = getPrefixCls('login')

const isPasswordLogin = ref(true)

const toTelephoneLogin = () => {
  isPasswordLogin.value = false
}

const toPasswordLogin = () => {
  isPasswordLogin.value = true
}

const icpNumber = computed(() => '城市管理数字化平台  |  技术支持：XX市城市管理局')
const toICO = () => {
  window.open('https://beian.miit.gov.cn/#/Integrated/index')
}
</script>

<template>
  <div
    :class="prefixCls"
    class="h-[100%] relative gov-login lt-sm:px-10px lt-xl:px-10px lt-md:px-10px"
  >
    <ElScrollbar class="h-full">
      <div class="gov-login-shell">
        <header class="gov-login-header">
          <div class="brand-mark">
            <Icon icon="ant-design:shop-filled" />
          </div>
          <strong>流动摊贩“一户一档”管理后台</strong>
        </header>

        <main class="gov-login-main">
          <div class="gov-login-hero">
            <h1>流动摊贩“一户一档”<br />管理后台</h1>
            <p>规范管理 · 便民服务 · 数据协同</p>
            <div class="hero-visual">
              <div class="city-skyline"></div>
              <div class="shield-card">
                <Icon icon="ant-design:shop-filled" />
                <span></span>
              </div>
              <div class="data-card data-card-left"></div>
              <div class="data-card data-card-right"></div>
            </div>
          </div>

          <Transition appear enter-active-class="animate__animated animate__fadeInRight">
            <div class="login-card">
              <div class="login-card-title">
                <Icon icon="ep:lock" />
                <span>用户登录</span>
              </div>
              <LoginForm v-if="isPasswordLogin" @to-telephone="toTelephoneLogin" />
              <TelephoneCodeForm v-else @to-password="toPasswordLogin" />
            </div>
          </Transition>
        </main>

        <footer class="gov-login-footer">
          <Icon icon="ep:lock" />
          <ElButton type="info" link @click="toICO">{{ icpNumber }}</ElButton>
          <span>ICP备12345678号-1</span>
          <span>公安备案 11010202003001号</span>
        </footer>
      </div>
    </ElScrollbar>
  </div>
</template>

<style lang="less" scoped>
@prefix-cls: ~'@{namespace}-login';

.@{prefix-cls} {
  overflow: auto;
  background: radial-gradient(circle at 18% 18%, rgba(53, 132, 255, 0.18), transparent 30%),
    linear-gradient(180deg, #f8fbff 0%, #edf5ff 55%, #f8fbff 100%);

  .gov-login-shell {
    min-height: 100vh;
    display: grid;
    grid-template-rows: 82px minmax(640px, 1fr) 66px;
  }

  .gov-login-header,
  .gov-login-footer {
    display: flex;
    align-items: center;
    padding: 0 36px;
    color: #1e3765;
    border-color: rgba(103, 132, 174, 0.18);
  }

  .gov-login-header {
    gap: 12px;
    border-bottom: 1px solid rgba(103, 132, 174, 0.18);
    font-size: 20px;
  }

  .brand-mark {
    display: grid;
    place-items: center;
    width: 36px;
    height: 36px;
    color: #fff;
    background: linear-gradient(145deg, #2f80ed, #0c57c5);
    border-radius: 8px;
    box-shadow: 0 10px 28px rgba(47, 128, 237, 0.25);
  }

  .gov-login-main {
    display: grid;
    grid-template-columns: minmax(460px, 1fr) 520px;
    gap: 72px;
    align-items: center;
    width: min(1260px, calc(100% - 80px));
    margin: 0 auto;
  }

  .gov-login-hero h1 {
    margin: 0;
    color: #092a63;
    font-size: 48px;
    line-height: 1.3;
    font-weight: 800;
    letter-spacing: 0;
  }

  .gov-login-hero p {
    margin: 22px 0 32px;
    color: #5b6c84;
    font-size: 18px;
  }

  .hero-visual {
    position: relative;
    height: 280px;
    overflow: hidden;
  }

  .city-skyline {
    position: absolute;
    inset: 30px 0 0;
    opacity: 0.65;
    background: linear-gradient(180deg, rgba(47, 128, 237, 0.18), rgba(47, 128, 237, 0)),
      repeating-linear-gradient(90deg, rgba(47, 128, 237, 0.18) 0 22px, transparent 22px 58px);
    clip-path: polygon(
      0 72%,
      8% 72%,
      8% 42%,
      14% 42%,
      14% 64%,
      23% 64%,
      23% 34%,
      31% 34%,
      31% 60%,
      42% 60%,
      42% 18%,
      49% 18%,
      49% 58%,
      61% 58%,
      61% 38%,
      70% 38%,
      70% 68%,
      83% 68%,
      83% 48%,
      92% 48%,
      92% 72%,
      100% 72%,
      100% 100%,
      0 100%
    );
  }

  .shield-card {
    position: absolute;
    left: 34%;
    top: 82px;
    display: grid;
    place-items: center;
    width: 120px;
    height: 138px;
    color: #fff;
    font-size: 52px;
    background: linear-gradient(160deg, #5aa1ff, #0c57c5);
    clip-path: polygon(50% 0, 95% 18%, 86% 80%, 50% 100%, 14% 80%, 5% 18%);
    box-shadow: 0 18px 50px rgba(47, 128, 237, 0.25);
  }

  .shield-card span {
    position: absolute;
    right: -8px;
    bottom: 18px;
    width: 42px;
    height: 42px;
    background: #fff;
    border-radius: 50%;
  }

  .shield-card span::after {
    position: absolute;
    left: 13px;
    top: 9px;
    width: 10px;
    height: 18px;
    border: solid #2f80ed;
    border-width: 0 5px 5px 0;
    transform: rotate(45deg);
    content: '';
  }

  .data-card {
    position: absolute;
    width: 135px;
    height: 74px;
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(47, 128, 237, 0.16);
    border-radius: 8px;
    box-shadow: 0 18px 42px rgba(47, 128, 237, 0.12);
  }

  .data-card::before,
  .data-card::after {
    position: absolute;
    left: 18px;
    height: 8px;
    border-radius: 4px;
    background: rgba(47, 128, 237, 0.32);
    content: '';
  }

  .data-card::before {
    top: 22px;
    width: 70px;
  }

  .data-card::after {
    top: 42px;
    width: 96px;
  }

  .data-card-left {
    left: 3%;
    bottom: 22px;
  }

  .data-card-right {
    right: 14%;
    bottom: 34px;
  }

  .login-card {
    padding: 40px 44px;
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid rgba(103, 132, 174, 0.16);
    border-radius: 8px;
    box-shadow: 0 24px 70px rgba(24, 67, 134, 0.12);
    backdrop-filter: blur(10px);
  }

  .login-card-title {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    color: #0d2f6b;
    font-size: 24px;
    font-weight: 700;
  }

  .login-card-title :deep(.el-icon) {
    display: grid;
    place-items: center;
    width: 32px;
    height: 32px;
    color: #fff;
    font-size: 17px;
    background: linear-gradient(145deg, #2f80ed, #0c57c5);
    border-radius: 50%;
  }

  .gov-login-footer {
    justify-content: center;
    gap: 18px;
    color: #7b8797;
    border-top: 1px solid rgba(103, 132, 174, 0.18);
    font-size: 14px;
  }

  @media (max-width: 1100px) {
    .gov-login-main {
      grid-template-columns: 1fr;
      width: min(560px, calc(100% - 32px));
      gap: 24px;
    }

    .gov-login-hero {
      display: none;
    }
  }

  @media (max-width: 640px) {
    .gov-login-shell {
      grid-template-rows: 72px minmax(560px, 1fr) auto;
    }

    .gov-login-header {
      padding: 0 16px;
      font-size: 16px;
    }

    .login-card {
      padding: 26px 20px;
    }

    .gov-login-footer {
      flex-wrap: wrap;
      padding: 14px 16px;
      gap: 8px 14px;
    }
  }
}
</style>
