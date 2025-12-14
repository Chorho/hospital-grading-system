<template>
  <div class="system-info">
    <h3 class="page-title">系统说明</h3>
    
    <!-- 系统概述 -->
    <div class="card mb-4">
      <div class="card-header bg-primary text-white">
        <h5 class="card-title mb-0">系统概述</h5>
      </div>
      <div class="card-body">
        <h5 class="card-title">医院等级评审进修考核系统</h5>
        <p class="card-text">版本: 1.0.0</p>
        <p class="card-text">本系统旨在为医院等级评审进修人员提供便捷、高效的在线考核平台，支持模拟测试、正式考核、题库管理等功能，帮助相关人员提升专业知识水平，顺利通过医院等级评审。</p>
      </div>
    </div>

    <!-- 菜单系统说明 -->
    <div class="card mb-4">
      <div class="card-header bg-info text-white">
        <h5 class="card-title mb-0">菜单系统说明</h5>
      </div>
      <div class="card-body">
        <h5 class="card-title">用户端菜单结构</h5>
        <div class="menu-structure">
          <ul class="menu-list">
            <li><span class="menu-icon">🏠</span> <strong>首页</strong>
              <ul class="sub-menu">
                <li><span class="menu-item">系统说明</span> - 查看系统功能介绍和使用指南</li>
              </ul>
            </li>
            <li><span class="menu-icon">📝</span> <strong>考试功能</strong>
              <ul class="sub-menu">
                <li><span class="menu-item">模拟测试</span> - 用于练习和自测，不计入正式考核成绩</li>
                <li><span class="menu-item">培训考核</span> - 正式的考核评估，成绩将被记录</li>
                <li><span class="menu-item">考试历史</span> - 查看所有历史考试记录和成绩</li>
              </ul>
            </li>
          </ul>
        </div>

        <h5 class="card-title mt-4">管理员菜单结构</h5>
        <div class="menu-structure">
          <ul class="menu-list">
            <li><span class="menu-icon">🏠</span> <strong>系统概览</strong>
              <ul class="sub-menu">
                <li><span class="menu-item">系统说明</span> - 查看系统功能介绍和使用指南</li>
                <li><span class="menu-item">考核概览</span> - 查看系统整体考核数据统计和分析</li>
              </ul>
            </li>
            <li><span class="menu-icon">📝</span> <strong>考试功能</strong>
              <ul class="sub-menu">
                <li><span class="menu-item">模拟测试</span> - 用于练习和自测，不计入正式考核成绩</li>
                <li><span class="menu-item">培训考核</span> - 正式的考核评估，成绩将被记录</li>
                <li><span class="menu-item">考试历史</span> - 查看所有历史考试记录和成绩</li>
              </ul>
            </li>
            <li><span class="menu-icon">⚙️</span> <strong>系统管理</strong>
              <ul class="sub-menu">
                <li><span class="menu-item">题库管理</span> - 管理系统中的所有试题，包括添加、编辑、删除和查询</li>
                <li><span class="menu-item">用户管理</span> - 管理系统用户，包括添加、编辑、删除用户和修改权限</li>
              </ul>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <!-- 功能模块说明 -->
    <div class="card mb-4">
      <div class="card-header bg-success text-white">
        <h5 class="card-title mb-0">功能模块说明</h5>
      </div>
      <div class="card-body">
        <div class="feature-section mb-3">
          <h5 class="feature-title">1. 模拟测试</h5>
          <p class="feature-desc">提供练习环境，用户可以自由选择题型和难度进行练习，系统会即时给出答案解析。此模式下的成绩不会被计入正式考核。</p>
        </div>
        <div class="feature-section mb-3">
          <h5 class="feature-title">2. 培训考核</h5>
          <p class="feature-desc">正式的考核评估，系统会随机生成一套完整的试题，用户需要在规定时间内完成答题。考核成绩将被记录并可在考试历史中查看。</p>
        </div>
        <div class="feature-section mb-3">
          <h5 class="feature-title">3. 考试历史</h5>
          <p class="feature-desc">记录用户所有的考试记录，包括考试时间、类型、成绩、用时等信息，用户可以查看历史考试的详细情况。</p>
        </div>
        <div class="feature-section mb-3">
          <h5 class="feature-title">4. 考核概览（管理员）</h5>
          <p class="feature-desc">为管理员提供系统整体考核数据统计，包括总考试次数、合格率、平均分数等关键指标，以及题库和用户考试的详细统计。</p>
        </div>
        <div class="feature-section mb-3">
          <h5 class="feature-title">5. 题库管理（管理员）</h5>
          <p class="feature-desc">管理员可以添加、编辑、删除试题，设置题目类型、难度等属性，维护系统题库内容。</p>
        </div>
        <div class="feature-section">
          <h5 class="feature-title">6. 用户管理（管理员）</h5>
          <p class="feature-desc">管理员可以添加新用户、修改用户信息、设置用户权限，以及查看和管理所有用户账号。</p>
        </div>
      </div>
    </div>

    <!-- 使用指南 -->
    <div class="card mb-4">
      <div class="card-header bg-warning text-white">
        <h5 class="card-title mb-0">使用指南</h5>
      </div>
      <div class="card-body">
        <div class="guide-section mb-3">
          <h5 class="guide-title">首次登录</h5>
          <ol class="guide-list">
            <li>输入管理员提供的用户名和初始密码</li>
            <li>首次登录后请立即修改密码</li>
            <li>完善个人信息</li>
          </ol>
        </div>
        <div class="guide-section mb-3">
          <h5 class="guide-title">参加考试</h5>
          <ol class="guide-list">
            <li>在菜单中选择"模拟测试"或"培训考核"</li>
            <li>阅读考试须知并点击开始考试</li>
            <li>在规定时间内完成所有题目</li>
            <li>点击提交按钮完成考试</li>
          </ol>
        </div>
        <div class="guide-section">
          <h5 class="guide-title">注意事项</h5>
          <ul class="guide-list">
            <li>系统支持状态保持功能，意外退出后可恢复进度</li>
            <li>培训考核过程中请勿刷新页面或关闭浏览器，以免影响考试结果</li>
            <li>如有技术问题，请联系系统管理员</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- 用户权限说明 -->
    <div class="card">
      <div class="card-header bg-secondary text-white">
        <h5 class="card-title mb-0">用户权限说明</h5>
      </div>
      <div class="card-body">
        <div class="permission-section">
          <h5 class="permission-title">普通用户</h5>
          <ul class="permission-list">
            <li>参加模拟测试</li>
            <li>参加培训考核</li>
            <li>查看个人考试历史</li>
            <li>修改个人密码</li>
          </ul>
        </div>
        <div class="permission-section mt-3">
          <h5 class="permission-title">管理员</h5>
          <ul class="permission-list">
            <li>拥有普通用户的所有权限</li>
            <li>查看系统考核概览</li>
            <li>管理系统题库</li>
            <li>管理系统用户</li>
            <li>设置系统参数</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SystemInfo'
}
</script>

<style scoped>
.system-info {
  max-width: 100%;
  margin: 0 auto;
}

.page-title {
  color: #334155;
  font-weight: 600;
  margin-bottom: 24px;
  border-bottom: 2px solid #3b82f6;
  padding-bottom: 12px;
}

/* 菜单结构样式 */
.menu-structure {
  background: #f8fafc;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
}

.menu-list {
  list-style-type: none;
  padding-left: 0;
}

.menu-list > li {
  margin-bottom: 12px;
  padding: 8px 0;
  border-bottom: 1px solid #e2e8f0;
}

.menu-list > li:last-child {
  border-bottom: none;
}

.menu-icon {
  margin-right: 8px;
  font-size: 1.2em;
}

.sub-menu {
  list-style-type: none;
  padding-left: 24px;
  margin-top: 8px;
}

.sub-menu li {
  margin-bottom: 6px;
  color: #475569;
}

.menu-item {
  font-weight: 500;
  color: #3b82f6;
  margin-right: 8px;
}

/* 功能模块样式 */
.feature-section {
  padding: 8px 0;
  border-bottom: 1px solid #f1f5f9;
}

.feature-section:last-child {
  border-bottom: none;
}

.feature-title {
  color: #1e40af;
  font-weight: 600;
  margin-bottom: 4px;
}

.feature-desc {
  color: #475569;
  margin-left: 8px;
}

/* 使用指南样式 */
.guide-section {
  padding: 8px 0;
}

.guide-title {
  color: #92400e;
  font-weight: 600;
  margin-bottom: 8px;
}

.guide-list {
  color: #475569;
  padding-left: 24px;
}

.guide-list li {
  margin-bottom: 6px;
}

/* 权限说明样式 */
.permission-section {
  background: #f8fafc;
  padding: 12px;
  border-radius: 6px;
}

.permission-title {
  color: #475569;
  font-weight: 600;
  margin-bottom: 8px;
}

.permission-list {
  color: #475569;
  padding-left: 24px;
}

.permission-list li {
  margin-bottom: 4px;
}
</style>