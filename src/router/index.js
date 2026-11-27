import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

// 开启历史模式
// vue2中使用的mode：history 实现

const routerHistory = createWebHistory();

const router = createRouter({
    history: routerHistory,
    routes: [
        {
            // 站点入口：直接进入首页（原「闲猫二手交易平台」封面页已下线）
            path:'/',
            redirect:'/welcome'
        },
        {
            path:'/welcome',
            component: () => import('../pages/welcome.vue'),
            meta:{
                need_login: false,
                index: 1
            }
        },
        {
            path:'/shop',
            component: () => import('../pages/shop.vue'),
            meta:{
                need_login: false,
                index: 2
            },
        },
        {
            // 登录 / 注册独立页面
            path:'/login',
            component: () => import('../pages/login.vue'),
            meta:{
                need_login: false,
                index: 1
            }
        },
        {
            // 发布闲置独立页面（需要登录）
            path:'/publish',
            component: () => import('../pages/publish.vue'),
            meta:{
                need_login: true,
                index: 2
            }
        },
        {
            // 商品详情独立页面
            path:'/goods/:id',
            component: () => import('../pages/goods.vue'),
            meta:{
                need_login: false,
                index: 2
            }
        },
        {
            // 卖家主页：卖家信息 + 在售商品
            path:'/seller/:id',
            component: () => import('../pages/seller.vue'),
            meta:{
                need_login: false,
                index: 2
            }
        },
        {
            // 订单详情 + 买家评价
            path:'/order/:id',
            component: () => import('../pages/order.vue'),
            meta:{
                need_login: true,
                index: 5
            }
        },
        {
            // 独立搜索页：热搜词、搜索历史、结果分页
            path:'/search',
            component: () => import('../pages/search.vue'),
            meta:{
                need_login: false,
                index: 2
            }
        },
        {
            // 分类管理（管理员）
            path:'/admin/category',
            component: () => import('../pages/adminCategory.vue'),
            meta:{
                need_login: true,
                index: 5
            }
        },
        {
            path:'/customer',
            component: () => import('../pages/person.vue'),
            meta:{
                need_login: false,
                index: 5
            },
        },
        {
            path:'/want',
            component: () => import('../pages/want.vue'),
            meta:{
                need_login: false,
                index: 3
            },
        },
        {
            path:'/circle',
            component: () => import('../pages/circle.vue'),
            meta:{
                need_login: false,
                index: 4
            },
        },
        // 未匹配的地址（含已下线的 /auction、/help）统一回首页，避免白屏
        {
            path:'/:pathMatch(.*)*',
            redirect:'/welcome'
        }
    ]
})

// 页面标题：路由切换后同步更新 document.title，便于多标签区分（演示时用户端 / 管理端常同时打开）
const PAGE_TITLES = [
    [/^\/$/, '闲猫二手 · 校园二手物品交易平台'],
    [/^\/welcome$/, '首页 · 闲猫二手'],
    [/^\/shop$/, '全部商品 · 闲猫二手'],
    [/^\/search$/, '搜索 · 闲猫二手'],
    [/^\/goods\//, '商品详情 · 闲猫二手'],
    [/^\/seller\//, '卖家主页 · 闲猫二手'],
    [/^\/login$/, '登录 / 注册 · 闲猫二手'],
    [/^\/publish$/, '发布闲置 · 闲猫二手'],
    [/^\/order\//, '订单详情 · 闲猫二手'],
    [/^\/customer$/, '个人中心 · 闲猫二手'],
    [/^\/want$/, '求购专区 · 闲猫二手'],
    [/^\/circle$/, '校园圈 · 闲猫二手'],
    [/^\/admin\/category$/, '分类管理 · 闲猫二手'],
]

router.afterEach(to => {
    const hit = PAGE_TITLES.find(([pattern]) => pattern.test(to.path))
    document.title = hit ? hit[1] : '闲猫二手 · 校园二手物品交易平台'
})

// 全局前置守卫：需要登录的页面直接跳登录页，并带上回跳地址
router.beforeEach(to => {
    if (!to.meta || !to.meta.need_login) return true
    const userStore = useUserStore()
    if (userStore.isLogged) return true
    return { path: '/login', query: { redirect: to.fullPath } }
})

export default router