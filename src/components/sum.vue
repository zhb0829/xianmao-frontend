<style scoped>
#sector {
  width: 100%;
  height: 100%;
  margin: 0 auto;
}
</style>
<template>
  <div id="sector">
  </div>
</template>

<script>
import * as echarts from 'echarts'

// 默认自动刷新周期（毫秒）：0 或小于 1000 视为关闭
const DEFAULT_REFRESH_INTERVAL = 15000

export default {
  name: 'sector',
  props: {
    input: {
      type: Array,
      default: () => []
    },
    // 父组件可传 :refresh-interval="30000" 调整周期，传 0 关闭自动刷新
    refreshInterval: {
      type: Number,
      default: DEFAULT_REFRESH_INTERVAL
    }
  },
  data() {
    return {
      ec: null,
      timer: null,
      loading: false,
      hasRendered: false,
      errReported: false
    }
  },
  mounted() {
    this.initChart();
    this.fetchData();
    this.startTimer();
    // 标签页从后台恢复可见时立即补一次，避免休眠期间数据陈旧
    document.addEventListener('visibilitychange', this.onVisibilityChange);
  },
  beforeUnmount() {
    // 清理定时器、事件监听与 echarts 实例，避免反复切换页面时泄漏
    this.stopTimer();
    window.removeEventListener('resize', this.onResize);
    document.removeEventListener('visibilitychange', this.onVisibilityChange);
    if (this.ec) {
      this.ec.dispose();
      this.ec = null;
    }
  },
  methods: {
    // 初始化：只创建实例、注册一次 resize，不再在此处取数
    initChart() {
      const dom = document.getElementById('sector');
      if (!dom) return;
      this.ec = echarts.init(dom);
      this.ec.showLoading();
      window.addEventListener('resize', this.onResize);
    },
    onResize() {
      if (this.ec) this.ec.resize();
    },
    onVisibilityChange() {
      if (document.visibilityState === 'visible') this.fetchData();
    },
    startTimer() {
      this.stopTimer();
      const ms = Number(this.refreshInterval);
      if (!Number.isFinite(ms) || ms < 1000) return;
      this.timer = window.setInterval(() => {
        this.fetchData();
      }, ms);
    },
    stopTimer() {
      if (this.timer) {
        window.clearInterval(this.timer);
        this.timer = null;
      }
    },
    buildOption(list) {
      return {
        title: {
          text: '商品种类比例',
          top: '6%',
          right: '5%'
        },
        tooltip: {
          trigger: 'item',
          formatter: '{b} {c}%'
        },
        series: [
          {
            name: '占比',
            type: 'pie',
            radius: '60%',
            center: ['40%', '50%'],
            data: list,
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            }
          }
        ]
      }
    },
    // 取数 + 渲染：首次完整构建，后续只更新 series.data，避免整图重播动画
    fetchData() {
      if (this.loading) return Promise.resolve();
      this.loading = true;
      return this.$http({
        method: 'get',
        url: 'manage/category'
      }).then(res => {
        const data = res.data || {};
        // 接口返回 0~1 小数，这里直接换算为百分比（保留真实比例，不做整数截断）
        const list = Object.keys(data).map(name => ({
          name,
          value: Number(data[name]) * 100
        }));
        if (!this.ec) return;
        if (!this.hasRendered) {
          this.ec.hideLoading();
          this.ec.setOption(this.buildOption(list));
          this.hasRendered = true;
        } else {
          this.ec.setOption({ series: [{ data: list }] });
        }
        this.errReported = false;
      }).catch(() => {
        if (this.ec) this.ec.hideLoading();
        // 轮询场景下只在首次失败时提示，避免刷屏
        if (!this.errReported) {
          this.errReported = true;
          this.$emit('showmsg', { info: '饼图数据加载失败', colorType: 3 });
        }
      }).finally(() => {
        this.loading = false;
      });
    },
    // 供父组件手动触发刷新（如「刷新图表」按钮）
    refresh() {
      return this.fetchData();
    }
  }
}
</script>