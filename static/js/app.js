/* GanMa Senior Assistant — Client Application */

const I18N = {
  en: {
    nav_todos: "To-Do List",
    nav_mic: "Home",
    nav_others: "Others",
    mic_gesture_hint: "Tap to go home. Hold to ask Gan Ma.",
    dismiss_mic_hint: "Dismiss microphone tip",
    home: "Home",
    back: "Back",
    choose_language: "Choose language",
    text_size: "Text size",
    text_size_description: "Choose a comfortable reading size.",
    text_size_normal: "Normal",
    text_size_large: "Large",
    text_size_extra_large: "Extra large",
    text_size_preview: "Preview",
    text_size_preview_copy: "This is how text will look.",
    text_size_save_error: "Text size is set for this session but could not be saved.",
    text_size_done: "Done",
    lang_switched: "Language switched to English",
    login_welcome: "Welcome to GanMa?!",
    login_sub: "Speak in your language, scan confusing letters, and check your government benefits — without typing.",
    login_spoken: "Welcome to GanMa. Your friendly Singapore senior co-pilot. Tap the red button to log in with Singpass, no typing needed.",
    login_singpass: "Log in with Singpass",
    login_myinfo_note: "To personalise your benefits and services",
    privacy_note: "Your information is used only to provide relevant help.",
    install_add_home: "Add GanMa?! to your home screen",
    install_save_phone: "Save GanMa?! to your phone",
    install_app: "Install App",
    singpass_modal_title: "Approve with 1 tap",
    singpass_modal_sub: "Choose a Singpass profile to auto-fill your age, CHAS, flat type & health eligibility.",
    persona_teo_sub: "Age 77 · Pioneer Generation · 2-room flat",
    persona_tan_sub: "Age 68 · Merdeka Generation · 3-room flat",
    syncing_singpass: "Syncing Singpass MyInfo...",
    singpass_sync_error: "Could not sync Singpass. Please try again.",
    welcome_toast: "Welcome, {name}!",
    greeting_prefix: "Morning",
    home_sub: "Eaten breakfast already? Anything you want to ask, just tell me.",
    tap_to_speak: "Tap and talk",
    lang_hint: "English, 华语, Melayu, தமிழ் or dialect — all can",
    try_saying_label: "Try saying:",
    voice_hint_examples: "Try saying: \"What benefits can I get?\"",
    chip_rank_benefits: "Rank my benefits",
    chip_rank_query: "Rank my eligible benefits",
    chip_open_scan: "Open Scan",
    chip_open_scan_query: "Open Scan",
    chip_check_scam: "Check scam call",
    chip_check_scam_query: "Is this call a scam?",
    reminder_set: "Reminder set:",
    next_reminder_heading: "Your next reminder",
    time_to_confirm: "Time to be confirmed",
    due_prefix: "Due",
    soon: "Soon",
    view: "View",
    todo_title: "To-Do List",
    todo_empty_spoken: "To-Do List. Everything is marked as done.",
    todo_spoken_prefix: "To-Do List. Coming up next:",
    coming_next: "Coming up next",
    already_done: "Already done",
    next_due: "Next due",
    where_label: "Where",
    polyclinic_default: "Polyclinic",
    one_time: "One-time",
    all_caught_up: "All caught up! Tap below to add a new to-do.",
    last_done: "Last done",
    recently: "Recently",
    undo: "Undo",
    remind_me: "Remind me",
    reminded: "Reminder set ✓",
    mark_done: "Mark as done",
    todo_filter_all: "All",
    todo_filter_upcoming: "Upcoming",
    todo_filter_done: "Done",
    add_a_task: "+ Add a task",
    or_label: "or",
    checked_for_you: "We've checked for you.",
    eligible_banner_sub: "{count} benefits you are eligible for.",
    in_simple_words: "In simple words...",
    key_information: "Key information",
    delete_todo: "Delete task",
    delete_todo_confirm_title: "Delete this task?",
    delete_todo_confirm_sub: "This will remove \"{title}\" from your To-Do List.",
    delete_todo_confirm_btn: "Yes, delete",
    deleted_todo_toast: "Task deleted",
    hl_open: "Open now",
    hl_closed: "Closed now",
    hl_always: "24 hours",
    official_site: "Open official website",
    official_site_note: "Official government website",
    next_recurring_toast: "Done! Next one added for {date}",
    next_recurring_hidden_toast: "Done! Next one is on {date}. It will show here from {show}.",
    delete_todo_error: "Could not delete task",
    say_new_todo: "Say a new to-do",
    remind_modal_title: "Set To-Do Notification",
    remind_now: "🔔 Notify me right now (Demo)",
    remind_10s: "⏱ Notify me in 10 seconds",
    remind_tomorrow: "📅 Tomorrow at 9:00 AM",
    remind_now_val: "Now (Demo)",
    remind_10s_val: "In 10 seconds",
    remind_tomorrow_val: "Tomorrow 9:00 AM",
    reminder_off_toast: "Reminder turned off",
    notification_set_toast: "Notification set: {label}",
    marked_done_toast: "Marked as done!",
    moved_back_toast: "Moved back to Coming up next",
    todo_added_toast: "Added to your To-Do List!",
    todo_add_error: "Could not add to-do",
    todo_network_error: "Network error adding to-do",
    others_title: "Others",
    others_spoken: "Others menu. Scan a letter, To-Do List, My Benefits, My Profile for {name}, or Talk to a person.",
    others_todo_sub: "{count} upcoming check-up / task · sends reminders",
    others_benefits_sub: "GovBenefits, MediHealth & CHAS eligibility",
    singpass_synced: "Singpass synced",
    my_benefits: "My Benefits",
    my_benefits_sub: "CHAS, CPF LIFE, Pioneer, vouchers",
    my_profile: "My Profile",
    scan_letter: "Scan a letter",
    scan_letter_sub: "Take a photo, hear what it says",
    talk_person: "Talk to a person",
    singpass_auto_checked: "Singpass Auto-Checked",
    schemes_applicable: "{count} Schemes Applicable",
    tab_all: "All",
    tab_govbenefits: "GovBenefits",
    tab_medihealth: "MediHealth",
    tab_chas: "CHAS",
    benefit_subsidy: "Benefit / Subsidy",
    eligible_now: "Eligible Now",
    check_label: "Check",
    how_to_claim: "How to claim",
    add_todo_short: "Add To-Do",
    read_short: "🔊 Read",
    hotlines_title: "Hotlines",
    hotlines_sub: "AIC / Silver Generation Office, CPF, CHAS and more",
    call_prefix: "📞 Call {num}",
    got_it: "Got it",
    benefits_spoken_intro: "My Benefits. Based on your Singpass profile, you are eligible for {count} schemes.",
    need_help: "Need help?",
    ask_benefits: "Ask about my benefits",
    my_health: "My health",
    verified: "Verified",
    gender: "Gender",
    age: "Age",
    marital_status: "Marital status",
    occupation: "Occupation",
    home_label: "Home",
    profile_benefits_sub: "View GovBenefits, MediHealth & CHAS eligibility",
    update_details: "Something wrong? Update my details",
    benefits_checked_line: "Checked with your Singpass details · {count} schemes",
    benefits_total_lead: "This year, you get about",
    benefits_total_cash: "{amount} cash",
    benefits_total_extra: "Plus MediSave top-ups and clinic discounts",
    benefits_todo_heading: "You need to do these · {count}",
    benefits_todo_none: "Nothing for you to do right now.",
    benefits_cards_heading: "Show these cards at the clinic",
    benefits_auto_heading: "Comes in by itself · no action needed",
    benefits_auto_show: "Tap to see all {count}",
    benefits_auto_hide: "Tap to hide the list",
    benefits_auto_next: "Next: {title}, {when}",
    show_me_how: "Show me how",
    benefits_in_todo: "In your To-Do List ✓",
    benefits_remind_note: "This also adds it to your To-Do List.",
    remind_on_day: "📆 On the day ({date})",
    benefits_reminder_toast: "Reminder set. Added to your To-Do List.",
    card_show_title: "Show this at the counter",
    card_show_note: "The clinic takes the discount off your bill. Bring your NRIC too.",
    cash_cpf: "CPF LIFE",
    cash_cdc: "CDC",
    cash_gstv: "GST Voucher",
    cash_bonus: "Seniors' Bonus",
    others_benefits_todo: "You need to do {count} things",
    others_benefits_todo_one: "You need to do 1 thing",
    profile_benefits_total: "About {amount} cash this year",
    switch_sign_out: "Switch account / Sign out of Singpass",
    signed_out_toast: "Signed out of Singpass",
    logout_error_toast: "Could not sign out right now. Please try again.",
    edit_profile_title: "Update my details",
    field_full_name: "Full Name",
    field_call_you: "What should GanMa call you?",
    field_age: "Age",
    field_gender: "Gender",
    gender_male: "Male",
    gender_female: "Female",
    field_marital: "Marital status",
    field_occupation: "Occupation",
    field_home: "Home",
    field_health: "Health conditions (comma separated)",
    save: "Save",
    profile_updated_toast: "Profile updated!",
    profile_update_error: "Could not update profile. Please try again.",
    you_asked: "You asked",
    top_benefits_ranked: "Top Benefits Ranked for You",
    useful_contacts: "Useful Contacts (Tap to Call)",
    eligible_short: "Eligible",
    ask_another: "Ask another question",
    ask_repeat_btn: "Repeat what I said",
    type_placeholder: "Or type your question...",
    thinking_toast: "GanMa is thinking...",
    could_not_reach: "Could not reach GanMa right now.",
    default_question: "What benefits can I get?",
    voice_say_todo: "Say your new to-do",
    voice_listening: "I'm listening, {name}",
    voice_speak_or_type: "Speak now, or type below if you prefer.",
    voice_listening_state: "I'm listening...",
    voice_starting_title: "Getting your microphone ready...",
    voice_requesting_mic: "Requesting microphone permission...",
    voice_hold_release: "Release to send your question.",
    voice_hold_again: "Permission was still being requested. Hold the Home microphone again to record.",
    voice_error_title: "Microphone unavailable",
    voice_permission_denied: "Microphone access is blocked. Allow it in your browser or device settings, then try again.",
    voice_mic_not_found: "No microphone was found. Connect a microphone or type your question.",
    voice_mic_busy: "The microphone is busy in another app. Close the other app and try again.",
    voice_mic_secure: "Microphone access needs HTTPS, localhost, and browser permission.",
    voice_record_too_short: "I didn't hear enough. Hold to speak a little longer, then try again.",
    voice_todo_details_ready: "I filled in the task details. Please check and edit them before adding.",
    voice_todo_parse_error: "I couldn't sort the task details. Please enter the task, time and place yourself.",
    voice_stop_and_send: "Stop and send",
    voice_cancel_assistant: "Cancel",
    voice_processing_state: "Let me check for you...",
    voice_answer_title: "Here's what I found",
    voice_confirm_todo_title: "Add this reminder?",
    voice_confirm_todo: "Yes, add reminder",
    voice_confirm_todo_prompt: "Would you like me to add {title} to your reminders?",
    voice_todo_cancelled: "Okay, I won't add that reminder.",
    voice_replay: "Read again",
    voice_stop_reading: "Stop reading",
    voice_ask_again: "Ask another question",
    voice_try_again: "Try again",
    voice_global_no_mic: "Microphone access isn't available. You can still type your question below.",
    voice_global_mic_error: "I couldn't start the microphone. Tap Try again or type below.",
    voice_no_mic: "Browser voice input isn't available here. Try the recording option below, or dictate with your keyboard.",
    voice_todo_placeholder: "e.g. Collect medicine at Polyclinic",
    voice_ask_placeholder: "e.g. What benefits can I get?",
    voice_record_audio: "Record voice",
    voice_stop_audio: "Stop and transcribe",
    voice_record_notice: "Tap the mic or Stop when you have finished speaking.",
    voice_recording: "Recording. Tap stop when you have finished speaking.",
    voice_transcribing: "Transcribing your recording...",
    voice_transcript_ready: "Transcript added below. Please check it before sending.",
    voice_record_unsupported: "Audio recording is not supported on this device. Use keyboard Dictation instead.",
    voice_transcription_unavailable: "Online transcription isn't configured. Use keyboard Dictation instead.",
    voice_transcription_failed: "Could not transcribe the audio. Please try again or type below.",
    voice_when: "When",
    voice_where: "Where",
    voice_tomorrow: "Tomorrow",
    voice_add_todo: "Add To-Do",
    voice_ask_ganma: "Ask GanMa",
    voice_no_speech: "Can you repeat that? I didn't catch what you said. Tap the pink mic to try again or type below.",
    voice_mic_error: "Safari couldn't start live dictation. Tap Record voice below to allow microphone access, or use your keyboard mic.",
    voice_unsupported: "Voice playback is not supported in this browser.",
    scan_sub: "Lay the letter flat. Hold your phone above it.",
    fit_box: "Fit the whole letter inside the box",
    take_photo: "Take photo",
    snap_photo: "Snap Photo",
    upload_photo_file: "Upload Photo File",
    camera_ready: "Point at the letter and tap Snap Photo.",
    choose_photos: "Choose from my photos",
    try_sample_label: "Recent scanned letters",
    scan_history_empty: "No scanned letters yet. Take a photo or choose a file above to save and view your scan records here.",
    scan_history_delete: "Delete scan record",
    scan_history_deleted: "Removed scan record",
    review_scanned_letter: "Review scanned letter",
    reading_letter: "Reading letter...",
    reading_your_letter: "Reading your letter...",
    translating_letter: "Translating letter into English...",
    letter_translate_failed: "Sorry, this letter couldn't be translated right now, so it's shown in its original language.",
    scan_sample_err: "Could not scan sample letter.",
    scan_upload_err: "Could not read letter.",
    upload_failed: "Upload failed.",
    scan_another: "Scan another letter",
    what_says: "What this letter says",
    read_to_me: "Read it to me",
    from_label: "From",
    dated_label: "Dated",
    letter_type_label: "Type of letter",
    important_label: "Important:",
    safety_check: "Safety Check",
    in_short: "In short",
    what_to_do: "What you need to do",
    add_to_todo: "Add to To-Do",
    ask_about_it: "Ask about it",
    ask_about_letter_query: "What do I need to do for this letter?",
    see_photo: "See the photo of the letter",
    photo_of_letter: "Photo of the letter",
    no_preview: "No image preview available.",
    close: "Close",
    get_help_phone: "Get help by phone",
    tap_call: "Tap a number to call.",
    emergency_heading: "Emergency",
    care_seniors_heading: "Care for seniors",
    other_support_heading: "Other support",
    toll_free_note: "1800 numbers are free from a home phone. Calling from a mobile may cost airtime.",
    hotlines_spoken: "Get help by phone. Emergency ambulance or fire 995, Police 999, Non-emergency ambulance 1777. Care for seniors AIC and Silver Generation Office 1800 650 6060.",
    call_confirm_prefix: "Call {name}?",
    call_now: "Call Now",
    cancel: "Cancel",
    letter_speech_from: "Letter from {sender}.",
    letter_speech_warning: "Warning. {label}.",
    letter_speech_main: "Main point: {summary}",
    letter_speech_important: "Important: {important}",
    letter_speech_steps_intro: "What you need to do:",
    letter_speech_step: "Step {num}: {step}",
    voice_permission_help: "Tip: Tap the lock or 'AA' icon in your browser bar, allow Microphone, then tap Record voice — or type below.",
    voice_countdown_left: "Listening ({sec}s left) — stop talking when done",
  },
  zh: {
    nav_todos: "待办清单",
    nav_mic: "主页",
    nav_others: "更多",
    mic_gesture_hint: "点按返回主页。按住以询问 Gan Ma。",
    dismiss_mic_hint: "关闭麦克风提示",
    home: "主页",
    back: "返回",
    choose_language: "选择语言",
    text_size: "文字大小",
    text_size_description: "请选择舒适的阅读字号。",
    text_size_normal: "标准",
    text_size_large: "大",
    text_size_extra_large: "特大",
    text_size_preview: "预览",
    text_size_preview_copy: "文字预览。",
    text_size_save_error: "本次会话已应用字号，但未能保存设置。",
    text_size_done: "完成",
    lang_switched: "已切换为华语",
    login_welcome: "欢迎使用 GanMa?!",
    login_sub: "用您熟悉的语言说话、扫描看不懂的信件，并查看政府福利——无需打字。",
    login_spoken: "欢迎使用 GanMa，您的贴心乐龄助手。点击红色按钮用 Singpass 一键登录，无需打字。",
    login_singpass: "使用 Singpass 登录",
    login_myinfo_note: "为您自动匹配福利与贴心服务",
    privacy_note: "您的资料仅用于为您提供相关帮助。",
    install_add_home: "将 GanMa?! 添加到主屏幕",
    install_save_phone: "将 GanMa?! 保存到手机",
    install_app: "安装应用",
    singpass_modal_title: "一键确认登录",
    singpass_modal_sub: "选择一个 Singpass 资料，自动填写您的年龄、CHAS、组屋类型和福利资格。",
    persona_teo_sub: "77岁 · 建国一代 · 二房式组屋",
    persona_tan_sub: "68岁 · 立国一代 · 三房式组屋",
    syncing_singpass: "正在同步 Singpass MyInfo...",
    singpass_sync_error: "无法同步 Singpass，请重试。",
    welcome_toast: "欢迎，{name}！",
    greeting_prefix: "早安",
    home_sub: "吃早餐了吗？有什么想问的，尽管跟我说。",
    tap_to_speak: "点击说话",
    lang_hint: "英语、华语、马来语、淡米尔语或方言——都可以",
    try_saying_label: "试着这样说：",
    voice_hint_examples: "试试说：“我能领什么福利？”",
    chip_rank_benefits: "帮我排列福利",
    chip_rank_query: "帮我查看和排列符合资格的福利",
    chip_open_scan: "打开扫描",
    chip_open_scan_query: "打开扫描",
    chip_check_scam: "检查诈骗电话",
    chip_check_scam_query: "这个电话是不是诈骗？",
    reminder_set: "已设提醒：",
    next_reminder_heading: "您的下一个提醒",
    time_to_confirm: "时间待确认",
    due_prefix: "时间：",
    soon: "近期",
    view: "查看",
    todo_title: "待办清单",
    todo_empty_spoken: "待办清单。所有事项都已完成。",
    todo_spoken_prefix: "待办清单。接下来要做：",
    coming_next: "接下来要做",
    already_done: "已经完成",
    next_due: "下次时间",
    where_label: "地点",
    polyclinic_default: "综合诊疗所",
    one_time: "一次性",
    all_caught_up: "全部完成了！点击下方添加新的待办事项。",
    last_done: "上次完成",
    recently: "最近",
    undo: "撤销",
    remind_me: "提醒我",
    reminded: "已设提醒 ✓",
    mark_done: "标记完成",
    todo_filter_all: "全部",
    todo_filter_upcoming: "待完成",
    todo_filter_done: "已完成",
    add_a_task: "+ 添加事项",
    or_label: "或",
    checked_for_you: "我们已为您核对完成。",
    eligible_banner_sub: "您共有 {count} 项符合资格的福利。",
    in_simple_words: "简单来说……",
    key_information: "重要信息",
    delete_todo: "删除事项",
    delete_todo_confirm_title: "确定要删除这个事项吗？",
    delete_todo_confirm_sub: "这将从您的待办清单中移除“{title}”。",
    delete_todo_confirm_btn: "确定删除",
    deleted_todo_toast: "已删除待办事项",
    hl_open: "现在开放",
    hl_closed: "现在关闭",
    hl_always: "24小时",
    official_site: "打开官方网站",
    official_site_note: "政府官方网站",
    next_recurring_toast: "完成！已添加下一次：{date}",
    next_recurring_hidden_toast: "完成！下一次是 {date}，将从 {show} 起显示在这里。",
    delete_todo_error: "无法删除该事项",
    say_new_todo: "说出新的待办事项",
    remind_modal_title: "设置待办提醒",
    remind_now: "🔔 马上提醒我（演示）",
    remind_10s: "⏱ 10秒后提醒我",
    remind_tomorrow: "📅 明天上午 9:00",
    remind_now_val: "立即（演示）",
    remind_10s_val: "10秒后",
    remind_tomorrow_val: "明天上午 9:00",
    reminder_off_toast: "已关闭提醒",
    notification_set_toast: "已设置提醒：{label}",
    marked_done_toast: "已标记完成！",
    moved_back_toast: "已移回待办事项",
    todo_added_toast: "已加入您的待办清单！",
    todo_add_error: "无法添加待办事项",
    todo_network_error: "网络错误，无法添加待办事项",
    others_title: "更多功能",
    others_spoken: "更多功能菜单。可扫描信件、查看待办清单、我的福利、{name}的个人资料，或致电真人求助。",
    others_todo_sub: "{count} 项待办体检/事项 · 可发送提醒",
    others_benefits_sub: "政府补助、医药保健与 CHAS 资格",
    singpass_synced: "已同步 Singpass",
    my_benefits: "我的福利",
    my_benefits_sub: "CHAS、CPF LIFE、建国一代、购物券",
    my_profile: "我的资料",
    scan_letter: "扫描信件",
    scan_letter_sub: "拍张照，听听信里说什么",
    talk_person: "致电真人求助",
    singpass_auto_checked: "Singpass 自动核对",
    schemes_applicable: "共有 {count} 项适用计划",
    tab_all: "全部",
    tab_govbenefits: "政府补助",
    tab_medihealth: "医药保健",
    tab_chas: "CHAS",
    benefit_subsidy: "福利 / 津贴",
    eligible_now: "现在符合资格",
    check_label: "查看",
    how_to_claim: "如何领取",
    add_todo_short: "加入待办",
    read_short: "🔊 朗读",
    hotlines_title: "求助热线",
    hotlines_sub: "护联中心（AIC）、公积金局、CHAS 等",
    call_prefix: "📞 拨打 {num}",
    got_it: "知道了",
    benefits_spoken_intro: "我的福利。根据您的 Singpass 资料，您符合 {count} 项计划。",
    need_help: "需要帮助？",
    ask_benefits: "询问我的福利",
    my_health: "我的健康",
    verified: "已验证",
    gender: "性别",
    age: "年龄",
    marital_status: "婚姻状况",
    occupation: "职业",
    home_label: "住所",
    profile_benefits_sub: "查看政府补助、医药保健与 CHAS 资格",
    update_details: "资料有误？更新我的资料",
    benefits_checked_line: "已根据您的 Singpass 资料核对 · 共 {count} 项计划",
    benefits_total_lead: "今年，您大约可获得",
    benefits_total_cash: "{amount} 现金",
    benefits_total_extra: "另有保健储蓄填补和诊所折扣",
    benefits_todo_heading: "您需要办理 · {count} 项",
    benefits_todo_none: "目前没有需要您办理的事项。",
    benefits_cards_heading: "看诊时出示这些卡",
    benefits_auto_heading: "自动发放 · 无需办理",
    benefits_auto_show: "点击查看全部 {count} 项",
    benefits_auto_hide: "点击收起",
    benefits_auto_next: "下一笔：{title}，{when}",
    show_me_how: "教我怎么做",
    benefits_in_todo: "已在待办清单 ✓",
    benefits_remind_note: "这也会加入您的待办清单。",
    remind_on_day: "📆 当天提醒（{date}）",
    benefits_reminder_toast: "已设提醒，并加入待办清单。",
    card_show_title: "在柜台出示这张卡",
    card_show_note: "诊所会从账单中扣除折扣。请同时携带身份证。",
    cash_cpf: "公积金终身入息",
    cash_cdc: "CDC购物券",
    cash_gstv: "消费税券",
    cash_bonus: "乐龄花红",
    others_benefits_todo: "您有 {count} 件事要办",
    others_benefits_todo_one: "您有 1 件事要办",
    profile_benefits_total: "今年约 {amount} 现金",
    switch_sign_out: "切换账户 / 退出 Singpass",
    signed_out_toast: "已退出 Singpass",
    logout_error_toast: "暂时无法退出登录，请重试。",
    edit_profile_title: "更新我的资料",
    field_full_name: "姓名",
    field_call_you: "希望 GanMa 怎么称呼您？",
    field_age: "年龄",
    field_gender: "性别",
    gender_male: "男",
    gender_female: "女",
    field_marital: "婚姻状况",
    field_occupation: "职业",
    field_home: "住所",
    field_health: "健康状况（用逗号分隔）",
    save: "保存",
    profile_updated_toast: "资料已更新！",
    profile_update_error: "无法更新个人资料，请重试。",
    you_asked: "您问了",
    top_benefits_ranked: "为您优先推荐的福利",
    useful_contacts: "常用求助电话（点击拨打）",
    eligible_short: "符合资格",
    ask_another: "再问一个问题",
    ask_repeat_btn: "再说一次",
    type_placeholder: "或者输入您的问题...",
    thinking_toast: "GanMa 正在思考...",
    could_not_reach: "暂时无法连接 GanMa。",
    default_question: "我可以领取哪些福利？",
    voice_say_todo: "说出您的新待办事项",
    voice_listening: "我在听呢，{name}",
    voice_speak_or_type: "请直接说话，也可以在下方打字。",
    voice_listening_state: "我在听……",
    voice_starting_title: "正在准备麦克风……",
    voice_requesting_mic: "正在请求麦克风权限……",
    voice_hold_release: "松开即可发送问题。",
    voice_hold_again: "麦克风权限仍在请求中。准备好后请再次按住主页麦克风录音。",
    voice_error_title: "无法使用麦克风",
    voice_permission_denied: "麦克风权限已被阻止。请在浏览器或设备设置中允许麦克风，然后重试。",
    voice_mic_not_found: "未找到麦克风。请连接麦克风或输入问题。",
    voice_mic_busy: "麦克风正在被其他应用使用。请关闭其他应用后重试。",
    voice_mic_secure: "麦克风需要 HTTPS、本地开发环境以及浏览器权限。",
    voice_record_too_short: "没有听清楚。请按住说久一点，然后重试。",
    voice_todo_details_ready: "任务详情已填好。请检查并编辑后再添加。",
    voice_todo_parse_error: "无法整理任务详情。请手动输入任务、时间和地点。",
    voice_stop_and_send: "停止并发送",
    voice_cancel_assistant: "取消",
    voice_processing_state: "我来帮您查一查……",
    voice_answer_title: "我查到了",
    voice_confirm_todo_title: "要添加这项提醒吗？",
    voice_confirm_todo: "确认添加提醒",
    voice_confirm_todo_prompt: "您要我把“{title}”加入提醒吗？",
    voice_todo_cancelled: "好的，我不会添加这项提醒。",
    voice_replay: "再读一次",
    voice_stop_reading: "停止朗读",
    voice_ask_again: "再问一个问题",
    voice_try_again: "重试",
    voice_global_no_mic: "无法使用麦克风。您仍可以在下方输入问题。",
    voice_global_mic_error: "无法启动麦克风。请点按“重试”或在下方输入。",
    voice_no_mic: "此浏览器无法直接识别语音。请使用下方录音选项，或使用键盘听写。",
    voice_todo_placeholder: "例如：去综合诊疗所拿药",
    voice_ask_placeholder: "例如：我可以领取哪些福利？",
    voice_record_audio: "录制语音",
    voice_stop_audio: "停止并转录",
    voice_record_notice: "说完后请点击麦克风或停止按钮。",
    voice_recording: "正在录音。说完后请点按停止。",
    voice_transcribing: "正在转录录音……",
    voice_transcript_ready: "转录内容已填入下方。发送前请先检查。",
    voice_record_unsupported: "此设备不支持录音。请使用键盘听写。",
    voice_transcription_unavailable: "在线转录尚未设置。请使用键盘听写。",
    voice_transcription_failed: "无法转录录音。请重试或在下方输入。",
    voice_when: "时间",
    voice_where: "地点",
    voice_tomorrow: "明天",
    voice_add_todo: "加入待办",
    voice_ask_ganma: "问问 GanMa",
    voice_no_speech: "刚才没听清楚，您可以再说一次吗？请点击粉色麦克风重试，或在下方打字。",
    voice_mic_error: "Safari 无法启动即时听写。请点击下方“录制语音”以允许麦克风权限，或使用键盘麦克风。",
    voice_unsupported: "当前浏览器不支持语音朗读。",
    scan_sub: "把信件放平，把手机拿在上方。",
    fit_box: "请把整封信放进框内",
    take_photo: "拍照",
    snap_photo: "立即拍照",
    upload_photo_file: "上传照片文件",
    camera_ready: "对准信件后点击“立即拍照”。",
    choose_photos: "从相册选择",
    try_sample_label: "已扫描的信件记录",
    scan_history_empty: "暂无扫描记录。上方拍照或选择文件后，您的信件记录会保存在这里方便随时查看。",
    scan_history_delete: "删除扫描记录",
    scan_history_deleted: "已删除扫描记录",
    review_scanned_letter: "查看并跟进信件",
    reading_letter: "正在阅读信件...",
    reading_your_letter: "正在识别您的信件...",
    translating_letter: "正在将信件内容翻译为中文...",
    letter_translate_failed: "抱歉，这封信暂时无法翻译，现以原文显示。",
    scan_sample_err: "无法读取示例信件。",
    scan_upload_err: "无法识别该信件。",
    upload_failed: "上传失败。",
    scan_another: "扫描另一封信",
    what_says: "信件内容说明",
    read_to_me: "读给我听",
    from_label: "寄件方",
    dated_label: "日期",
    letter_type_label: "信件类型",
    important_label: "重要提示：",
    safety_check: "安全检查",
    in_short: "简短说明",
    what_to_do: "您需要做什么",
    add_to_todo: "加入待办",
    ask_about_it: "询问这封信",
    ask_about_letter_query: "这封信我需要做什么？",
    see_photo: "查看信件照片",
    photo_of_letter: "信件照片",
    no_preview: "暂无照片预览。",
    close: "关闭",
    get_help_phone: "电话求助",
    tap_call: "点击号码即可拨打。",
    emergency_heading: "紧急电话",
    care_seniors_heading: "乐龄关怀服务",
    other_support_heading: "其他援助",
    toll_free_note: "使用家用固定电话拨打 1800 号码免费；使用手机拨打可能会产生通话费。",
    hotlines_spoken: "电话求助。紧急救护车或消防 995，警察 999，非紧急救护车 1777。乐龄关怀护联中心与银发族办事处 1800 650 6060。",
    call_confirm_prefix: "要拨打 {name} 吗？",
    call_now: "立即拨打",
    cancel: "取消",
    letter_speech_from: "来自{sender}的信件。",
    letter_speech_warning: "请注意！{label}。",
    letter_speech_main: "重点说明：{summary}",
    letter_speech_important: "重要提醒：{important}",
    letter_speech_steps_intro: "您需要做的步骤：",
    letter_speech_step: "第{num}步：{step}",
    voice_permission_help: "提示：点击浏览器地址栏的锁形或“AA”图标，允许使用麦克风后再点“录制语音”，也可以在上方直接打字。",
    voice_countdown_left: "正在聆听（剩余 {sec} 秒）— 说完停下即可自动识别",
  },
  ms: {
    nav_todos: "Senarai Tugas",
    nav_mic: "Utama",
    nav_others: "Lain-lain",
    mic_gesture_hint: "Tekan untuk ke laman utama. Tekan dan tahan untuk tanya Gan Ma.",
    dismiss_mic_hint: "Tutup petua mikrofon",
    home: "Utama",
    back: "Kembali",
    choose_language: "Pilih bahasa",
    text_size: "Saiz teks",
    text_size_description: "Pilih saiz yang selesa untuk dibaca.",
    text_size_normal: "Biasa",
    text_size_large: "Besar",
    text_size_extra_large: "Sangat besar",
    text_size_preview: "Pratonton",
    text_size_preview_copy: "Beginilah rupa teks.",
    text_size_save_error: "Saiz teks digunakan untuk sesi ini tetapi tidak dapat disimpan.",
    text_size_done: "Selesai",
    lang_switched: "Bahasa ditukar ke Melayu",
    login_welcome: "Selamat datang ke GanMa?!",
    login_sub: "Bercakap dalam bahasa anda, imbas surat yang mengelirukan, dan semak bantuan kerajaan — tanpa perlu menaip.",
    login_spoken: "Selamat datang ke GanMa. Pembantu warga emas Singapura anda. Tekan butang merah untuk log masuk dengan Singpass.",
    login_singpass: "Log masuk dengan Singpass",
    login_myinfo_note: "Untuk memadankan manfaat dan perkhidmatan anda",
    privacy_note: "Maklumat anda hanya digunakan untuk memberi bantuan yang sesuai.",
    install_add_home: "Tambah GanMa?! ke skrin utama anda",
    install_save_phone: "Simpan GanMa?! ke telefon anda",
    install_app: "Pasang Aplikasi",
    singpass_modal_title: "Sahkan dengan 1 tekan",
    singpass_modal_sub: "Pilih profil Singpass untuk mengisi umur, CHAS, jenis rumah & kelayakan manfaat anda secara automatik.",
    persona_teo_sub: "Umur 77 · Generasi Perintis · Flat 2 bilik",
    persona_tan_sub: "Umur 68 · Generasi Merdeka · Flat 3 bilik",
    syncing_singpass: "Menyelaras Singpass MyInfo...",
    singpass_sync_error: "Tidak dapat menyegerakkan Singpass. Sila cuba lagi.",
    welcome_toast: "Selamat datang, {name}!",
    greeting_prefix: "Selamat pagi",
    home_sub: "Sudah makan sarapan? Apa-apa nak tanya, cakap sahaja.",
    tap_to_speak: "Tekan dan cakap",
    lang_hint: "English, 华语, Melayu, தமிழ் atau dialek — semua boleh",
    try_saying_label: "Cuba sebut:",
    voice_hint_examples: "Cuba sebut: \"Apakah manfaat yang saya dapat?\"",
    chip_rank_benefits: "Susun manfaat saya",
    chip_rank_query: "Susun manfaat yang saya layak",
    chip_open_scan: "Buka Imbas",
    chip_open_scan_query: "Buka imbas",
    chip_check_scam: "Semak panggilan penipuan",
    chip_check_scam_query: "Adakah panggilan ini penipuan?",
    reminder_set: "Peringatan aktif:",
    next_reminder_heading: "Peringatan anda yang seterusnya",
    time_to_confirm: "Masa belum disahkan",
    due_prefix: "Tarikh",
    soon: "Tidak lama lagi",
    view: "Lihat",
    todo_title: "Senarai Tugas",
    todo_empty_spoken: "Senarai Tugas. Semua tugasan telah selesai.",
    todo_spoken_prefix: "Senarai Tugas. Seterusnya:",
    coming_next: "Seterusnya",
    already_done: "Sudah selesai",
    next_due: "Tarikh seterusnya",
    where_label: "Di mana",
    polyclinic_default: "Poliklinik",
    one_time: "Sekali sahaja",
    all_caught_up: "Semua selesai! Tekan di bawah untuk menambah tugas baharu.",
    last_done: "Terakhir selesai",
    recently: "Baru-baru ini",
    undo: "Batal",
    remind_me: "Ingatkan saya",
    reminded: "Peringatan aktif ✓",
    mark_done: "Tandakan selesai",
    todo_filter_all: "Semua",
    todo_filter_upcoming: "Akan datang",
    todo_filter_done: "Selesai",
    add_a_task: "+ Tambah tugas",
    or_label: "atau",
    checked_for_you: "Kami telah semak untuk anda.",
    eligible_banner_sub: "{count} manfaat yang anda layak terima.",
    in_simple_words: "Dengan kata mudah...",
    key_information: "Maklumat penting",
    delete_todo: "Padam tugas",
    delete_todo_confirm_title: "Padam tugas ini?",
    delete_todo_confirm_sub: "Ini akan membuang \"{title}\" daripada Senarai Tugas anda.",
    delete_todo_confirm_btn: "Ya, padam",
    deleted_todo_toast: "Tugas dipadamkan",
    hl_open: "Dibuka sekarang",
    hl_closed: "Ditutup sekarang",
    hl_always: "24 jam",
    official_site: "Buka laman web rasmi",
    official_site_note: "Laman web rasmi kerajaan",
    next_recurring_toast: "Selesai! Yang seterusnya ditambah untuk {date}",
    next_recurring_hidden_toast: "Selesai! Yang seterusnya pada {date}. Ia akan muncul di sini mulai {show}.",
    delete_todo_error: "Tidak dapat memadamkan tugas",
    say_new_todo: "Sebut tugas baharu",
    remind_modal_title: "Tetapkan Pemberitahuan Tugas",
    remind_now: "🔔 Beritahu saya sekarang (Demo)",
    remind_10s: "⏱ Beritahu dalam 10 saat",
    remind_tomorrow: "📅 Esok jam 9:00 pagi",
    remind_now_val: "Sekarang (Demo)",
    remind_10s_val: "Dalam 10 saat",
    remind_tomorrow_val: "Esok 9:00 PG",
    reminder_off_toast: "Peringatan dimatikan",
    notification_set_toast: "Pemberitahuan ditetapkan: {label}",
    marked_done_toast: "Ditandakan selesai!",
    moved_back_toast: "Dipindahkan semula ke Seterusnya",
    todo_added_toast: "Ditambah ke Senarai Tugas anda!",
    todo_add_error: "Tidak dapat menambah tugas",
    todo_network_error: "Ralat rangkaian semasa menambah tugas",
    others_title: "Lain-lain",
    others_spoken: "Menu lain-lain. Imbas surat, Senarai Tugas, Manfaat Saya, Profil Saya untuk {name}, atau Hubungi petugas.",
    others_todo_sub: "{count} pemeriksaan / tugas akan datang · hantar peringatan",
    others_benefits_sub: "Kelayakan GovBenefits, MediHealth & CHAS",
    singpass_synced: "Singpass diselaraskan",
    my_benefits: "Manfaat Saya",
    my_benefits_sub: "CHAS, CPF LIFE, Pioneer, baucar",
    my_profile: "Profil Saya",
    scan_letter: "Imbas surat",
    scan_letter_sub: "Ambil gambar, dengar kandungannya",
    talk_person: "Hubungi petugas",
    singpass_auto_checked: "Disemak Automatik Singpass",
    schemes_applicable: "{count} Skim Layak",
    tab_all: "Semua",
    tab_govbenefits: "GovBenefits",
    tab_medihealth: "MediHealth",
    tab_chas: "CHAS",
    benefit_subsidy: "Manfaat / Subsidi",
    eligible_now: "Layak Sekarang",
    check_label: "Semak",
    how_to_claim: "Cara menuntut",
    add_todo_short: "Tambah Tugas",
    read_short: "🔊 Baca",
    hotlines_title: "Talian Bantuan",
    hotlines_sub: "AIC / Pejabat Generasi Perak, CPF, CHAS dan lain-lain",
    call_prefix: "📞 Hubungi {num}",
    got_it: "Faham",
    benefits_spoken_intro: "Manfaat Saya. Berdasarkan profil Singpass anda, anda layak untuk {count} skim.",
    need_help: "Perlukan bantuan?",
    ask_benefits: "Tanya tentang manfaat saya",
    my_health: "Kesihatan saya",
    verified: "Disahkan",
    gender: "Jantina",
    age: "Umur",
    marital_status: "Status perkahwinan",
    occupation: "Pekerjaan",
    home_label: "Rumah",
    profile_benefits_sub: "Lihat kelayakan GovBenefits, MediHealth & CHAS",
    update_details: "Ada kesilapan? Kemas kini butiran",
    benefits_checked_line: "Disemak dengan butiran Singpass anda · {count} skim",
    benefits_total_lead: "Tahun ini, anda dapat kira-kira",
    benefits_total_cash: "{amount} tunai",
    benefits_total_extra: "Serta tambahan MediSave dan diskaun klinik",
    benefits_todo_heading: "Anda perlu buat ini · {count}",
    benefits_todo_none: "Tiada apa-apa untuk dibuat sekarang.",
    benefits_cards_heading: "Tunjukkan kad ini di klinik",
    benefits_auto_heading: "Diberi secara automatik · tiada tindakan",
    benefits_auto_show: "Tekan untuk lihat semua {count}",
    benefits_auto_hide: "Tekan untuk sembunyi",
    benefits_auto_next: "Seterusnya: {title}, {when}",
    show_me_how: "Tunjukkan caranya",
    benefits_in_todo: "Dalam Senarai Tugas ✓",
    benefits_remind_note: "Ini juga ditambah ke Senarai Tugas anda.",
    remind_on_day: "📆 Pada hari itu ({date})",
    benefits_reminder_toast: "Peringatan ditetapkan. Ditambah ke Senarai Tugas.",
    card_show_title: "Tunjukkan ini di kaunter",
    card_show_note: "Klinik akan tolak diskaun daripada bil anda. Bawa NRIC juga.",
    cash_cpf: "CPF LIFE",
    cash_cdc: "CDC",
    cash_gstv: "Baucar GST",
    cash_bonus: "Bonus Warga Emas",
    others_benefits_todo: "Anda perlu buat {count} perkara",
    others_benefits_todo_one: "Anda perlu buat 1 perkara",
    profile_benefits_total: "Kira-kira {amount} tunai tahun ini",
    switch_sign_out: "Tukar akaun / Log keluar Singpass",
    signed_out_toast: "Log keluar dari Singpass",
    logout_error_toast: "Tidak dapat log keluar sekarang. Sila cuba lagi.",
    edit_profile_title: "Kemas kini butiran saya",
    field_full_name: "Nama Penuh",
    field_call_you: "Apakah nama panggilan anda?",
    field_age: "Umur",
    field_gender: "Jantina",
    gender_male: "Lelaki",
    gender_female: "Perempuan",
    field_marital: "Status perkahwinan",
    field_occupation: "Pekerjaan",
    field_home: "Rumah",
    field_health: "Keadaan kesihatan (asingkan dengan koma)",
    save: "Simpan",
    profile_updated_toast: "Profil dikemas kini!",
    profile_update_error: "Tidak dapat mengemas kini profil. Sila cuba lagi.",
    you_asked: "Anda bertanya",
    top_benefits_ranked: "Manfaat Terbaik Untuk Anda",
    useful_contacts: "Nombor Berguna (Tekan untuk Telefon)",
    eligible_short: "Layak",
    ask_another: "Tanya soalan lain",
    ask_repeat_btn: "Ulang semula",
    type_placeholder: "Atau taip soalan anda...",
    thinking_toast: "GanMa sedang berfikir...",
    could_not_reach: "Tidak dapat menghubungi GanMa buat masa ini.",
    default_question: "Apakah manfaat yang saya boleh dapat?",
    voice_say_todo: "Sebut tugas baharu anda",
    voice_listening: "Saya mendengar, {name}",
    voice_speak_or_type: "Bercakap sekarang, atau taip di bawah jika mahu.",
    voice_listening_state: "Saya sedang mendengar...",
    voice_starting_title: "Sedang menyediakan mikrofon...",
    voice_requesting_mic: "Meminta kebenaran mikrofon...",
    voice_hold_release: "Lepaskan untuk menghantar soalan.",
    voice_hold_again: "Kebenaran masih diminta. Tekan dan tahan mikrofon Utama sekali lagi selepas sedia.",
    voice_error_title: "Mikrofon tidak tersedia",
    voice_permission_denied: "Akses mikrofon disekat. Benarkannya dalam tetapan pelayar atau peranti, kemudian cuba lagi.",
    voice_mic_not_found: "Mikrofon tidak ditemui. Sambungkan mikrofon atau taip soalan anda.",
    voice_mic_busy: "Mikrofon sedang digunakan oleh aplikasi lain. Tutup aplikasi itu dan cuba lagi.",
    voice_mic_secure: "Akses mikrofon memerlukan HTTPS, localhost dan kebenaran pelayar.",
    voice_record_too_short: "Saya tidak dengar dengan jelas. Tekan dan tahan lebih lama, kemudian cuba lagi.",
    voice_todo_details_ready: "Butiran tugas telah diisi. Semak dan edit sebelum menambah.",
    voice_todo_parse_error: "Butiran tugas tidak dapat disusun. Masukkan tugas, masa dan tempat sendiri.",
    voice_stop_and_send: "Berhenti dan hantar",
    voice_cancel_assistant: "Batal",
    voice_processing_state: "Biar saya semak untuk anda...",
    voice_answer_title: "Ini yang saya temui",
    voice_confirm_todo_title: "Tambah peringatan ini?",
    voice_confirm_todo: "Ya, tambah peringatan",
    voice_confirm_todo_prompt: "Adakah anda mahu saya menambah {title} sebagai peringatan?",
    voice_todo_cancelled: "Baik, saya tidak akan menambah peringatan itu.",
    voice_replay: "Baca sekali lagi",
    voice_stop_reading: "Henti bacaan",
    voice_ask_again: "Tanya soalan lain",
    voice_try_again: "Cuba lagi",
    voice_global_no_mic: "Mikrofon tidak tersedia. Anda masih boleh menaip soalan di bawah.",
    voice_global_mic_error: "Mikrofon tidak dapat dimulakan. Tekan Cuba lagi atau taip di bawah.",
    voice_no_mic: "Input suara pelayar tidak tersedia. Cuba pilihan rakaman di bawah atau gunakan imlak papan kekunci.",
    voice_todo_placeholder: "cth. Ambil ubat di Poliklinik",
    voice_ask_placeholder: "cth. Apakah manfaat yang boleh saya dapat?",
    voice_record_audio: "Rakam suara",
    voice_stop_audio: "Henti dan transkripsikan",
    voice_record_notice: "Tekan mikrofon atau Henti selepas selesai bercakap.",
    voice_recording: "Sedang merakam. Tekan henti selepas selesai bercakap.",
    voice_transcribing: "Sedang mentranskripsikan rakaman...",
    voice_transcript_ready: "Transkrip telah dimasukkan di bawah. Semak sebelum menghantar.",
    voice_record_unsupported: "Rakaman audio tidak disokong pada peranti ini. Gunakan imlak papan kekunci.",
    voice_transcription_unavailable: "Transkripsi dalam talian belum disediakan. Gunakan imlak papan kekunci.",
    voice_transcription_failed: "Audio tidak dapat ditranskripsikan. Cuba lagi atau taip di bawah.",
    voice_when: "Bila",
    voice_where: "Di mana",
    voice_tomorrow: "Esok",
    voice_add_todo: "Tambah Tugas",
    voice_ask_ganma: "Tanya GanMa",
    voice_no_speech: "Boleh ulang semula? Saya kurang jelas tadi. Tekan mikrofon merah jambu untuk cuba lagi atau taip di bawah.",
    voice_mic_error: "Safari tidak dapat memulakan imlak terus. Tekan Rakam suara di bawah untuk benarkan akses mikrofon, atau guna mikrofon papan kekunci.",
    voice_unsupported: "Main balik suara tidak disokong dalam pelayar ini.",
    scan_sub: "Letakkan surat rata. Pegang telefon di atasnya.",
    fit_box: "Muatkan seluruh surat dalam kotak",
    take_photo: "Ambil gambar",
    snap_photo: "Tangkap Gambar",
    upload_photo_file: "Muat Naik Fail Gambar",
    camera_ready: "Halakan ke surat dan tekan Tangkap Gambar.",
    choose_photos: "Pilih dari gambar saya",
    try_sample_label: "Rekod surat yang diimbas",
    scan_history_empty: "Belum ada rekod imbasan. Ambil foto atau pilih fail di atas untuk menyimpan rekod surat anda di sini.",
    scan_history_delete: "Padam rekod imbasan",
    scan_history_deleted: "Rekod imbasan dipadam",
    review_scanned_letter: "Semak dan susulan surat",
    reading_letter: "Membaca surat...",
    reading_your_letter: "Membaca surat anda...",
    translating_letter: "Menterjemah surat ke Bahasa Melayu...",
    letter_translate_failed: "Maaf, surat ini tidak dapat diterjemahkan sekarang, jadi ia dipaparkan dalam bahasa asalnya.",
    scan_sample_err: "Tidak dapat mengimbas surat contoh.",
    scan_upload_err: "Tidak dapat membaca surat.",
    upload_failed: "Muat naik gagal.",
    scan_another: "Imbas surat lain",
    what_says: "Isi surat ini",
    read_to_me: "Bacakan untuk saya",
    from_label: "Daripada",
    dated_label: "Bertarikh",
    letter_type_label: "Jenis surat",
    important_label: "Penting:",
    safety_check: "Semakan Keselamatan",
    in_short: "Ringkasnya",
    what_to_do: "Apa yang perlu dibuat",
    add_to_todo: "Tambah ke Tugas",
    ask_about_it: "Tanya tentang surat ini",
    ask_about_letter_query: "Apa yang perlu saya buat untuk surat ini?",
    see_photo: "Lihat gambar surat",
    photo_of_letter: "Gambar surat",
    no_preview: "Tiada pratonton gambar tersedia.",
    close: "Tutup",
    get_help_phone: "Bantuan telefon",
    tap_call: "Tekan nombor untuk menelefon.",
    emergency_heading: "Kecemasan",
    care_seniors_heading: "Penjagaan warga emas",
    other_support_heading: "Sokongan lain",
    toll_free_note: "Nombor 1800 adalah percuma dari telefon rumah. Panggilan dari telefon bimbit mungkin dikenakan caj.",
    hotlines_spoken: "Bantuan telefon. Ambulans kecemasan atau bomba 995, Polis 999, Ambulans bukan kecemasan 1777. Penjagaan warga emas AIC 1800 650 6060.",
    call_confirm_prefix: "Hubungi {name}?",
    call_now: "Hubungi Sekarang",
    cancel: "Batal",
    letter_speech_from: "Surat daripada {sender}.",
    letter_speech_warning: "Amaran. {label}.",
    letter_speech_main: "Isi utama: {summary}",
    letter_speech_important: "Penting: {important}",
    letter_speech_steps_intro: "Apa yang perlu dibuat:",
    letter_speech_step: "Langkah {num}: {step}",
    voice_permission_help: "Petua: Tekan ikon kunci atau 'AA' di bar pelayar, benarkan Mikrofon, kemudian cuba lagi — atau taip di atas.",
    voice_countdown_left: "Mendengar ({sec}s lagi) — berhenti bercakap apabila selesai",
  },
  ta: {
    nav_todos: "செய்ய வேண்டியவை",
    nav_mic: "முகப்பு",
    nav_others: "மற்றவை",
    mic_gesture_hint: "முகப்புக்குச் செல்ல தட்டவும். Gan Ma-விடம் கேட்க அழுத்திப் பிடிக்கவும்.",
    dismiss_mic_hint: "மைக் குறிப்பை மூடு",
    home: "முகப்பு",
    back: "பின்",
    choose_language: "மொழியைத் தேர்ந்தெடுக்கவும்",
    text_size: "எழுத்து அளவு",
    text_size_description: "வசதியாகப் படிக்க எழுத்து அளவைத் தேர்ந்தெடுக்கவும்.",
    text_size_normal: "இயல்பு",
    text_size_large: "பெரியது",
    text_size_extra_large: "மிகப் பெரியது",
    text_size_preview: "முன்னோட்டம்",
    text_size_preview_copy: "எழுத்து இவ்வாறு இருக்கும்.",
    text_size_save_error: "இந்த அமர்வில் எழுத்து அளவு மாற்றப்பட்டது; ஆனால் சேமிக்க முடியவில்லை.",
    text_size_done: "முடிந்தது",
    lang_switched: "மொழி தமிழ் ஆக மாற்றப்பட்டது",
    login_welcome: "GanMa?!-க்கு வரவேற்கிறோம்",
    login_sub: "உங்கள் மொழியில் பேசுங்கள், புரியாத கடிதங்களை ஸ்கேன் செய்யுங்கள், அரசு சலுகைகளைப் பாருங்கள் — தட்டச்சு செய்யத் தேவையில்லை.",
    login_spoken: "GanMa-க்கு வரவேற்கிறோம். சிங்கப்பூர் மூத்தோருக்கான உங்கள் உதவியாளர். Singpass மூலம் உள்நுழைய சிவப்பு பொத்தானை அழுத்தவும்.",
    login_singpass: "Singpass மூலம் உள்நுழையவும்",
    login_myinfo_note: "உங்கள் சலுகைகள் மற்றும் சேவைகளைத் தனிப்பயனாக்க",
    privacy_note: "உங்களுக்குத் தேவையான உதவியை வழங்க மட்டுமே உங்கள் தகவல் பயன்படுத்தப்படும்.",
    install_add_home: "முகப்புத் திரையில் GanMa?! சேர்க்கவும்",
    install_save_phone: "தொலைபேசியில் GanMa?! சேமிக்கவும்",
    install_app: "செயலி நிறுவு",
    singpass_modal_title: "1 தட்டலில் அனுமதிக்கவும்",
    singpass_modal_sub: "உங்கள் வயது, CHAS, வீட்டு வகை & சலுகைத் தகுதியை தானாக நிரப்ப Singpass சுயவிவரத்தைத் தேர்ந்தெடுக்கவும்.",
    persona_teo_sub: "வயது 77 · முன்னோடி தலைமுறை · 2-அறை வீடு",
    persona_tan_sub: "வயது 68 · மெர்டேக்கா தலைமுறை · 3-அறை வீடு",
    syncing_singpass: "Singpass MyInfo இணைக்கப்படுகிறது...",
    singpass_sync_error: "Singpass-ஐ ஒத்திசைக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
    welcome_toast: "வரவேற்கிறோம், {name}!",
    greeting_prefix: "காலை வணக்கம்",
    home_sub: "காலை உணவு சாப்பிட்டீர்களா? எதைப் பற்றியும் கேளுங்கள்.",
    tap_to_speak: "தட்டிப் பேசுங்கள்",
    lang_hint: "English, 华语, Melayu, தமிழ் அல்லது வட்டார மொழி — எல்லாம் பேசலாம்",
    try_saying_label: "இப்படிச் சொல்லிப் பாருங்கள்:",
    voice_hint_examples: "\"எனக்கு என்ன சலுகைகள் கிடைக்கும்?\" என்று கேளுங்கள்",
    chip_rank_benefits: "என் சலுகைகளை வரிசைப்படுத்து",
    chip_rank_query: "எனக்கு தகுதியான சலுகைகளை வரிசைப்படுத்து",
    chip_open_scan: "ஸ்கேன் திற",
    chip_open_scan_query: "ஸ்கேன் திற",
    chip_check_scam: "மோசடி அழைப்பா எனப் பார்",
    chip_check_scam_query: "இந்த அழைப்பு மோசடியா?",
    reminder_set: "நினைவூட்டல் அமைக்கப்பட்டது:",
    next_reminder_heading: "உங்கள் அடுத்த நினைவூட்டல்",
    time_to_confirm: "நேரம் உறுதிசெய்யப்படவில்லை",
    due_prefix: "தேதி",
    soon: "விரைவில்",
    view: "பார்",
    todo_title: "செய்ய வேண்டியவை",
    todo_empty_spoken: "செய்ய வேண்டியவை. அனைத்தும் முடிந்துவிட்டன.",
    todo_spoken_prefix: "செய்ய வேண்டியவை. அடுத்து வருபவை:",
    coming_next: "அடுத்து வருபவை",
    already_done: "முடிந்தவை",
    next_due: "அடுத்த தேதி",
    where_label: "எங்கே",
    polyclinic_default: "பாலிகிளினிக்",
    one_time: "ஒரு முறை",
    all_caught_up: "அனைத்தும் முடிந்துவிட்டன! புதிய பணியைச் சேர்க்க கீழே தட்டவும்.",
    last_done: "கடைசியாக செய்தது",
    recently: "சமீபத்தில்",
    undo: "மீளப்பெறு",
    remind_me: "நினைவூட்டு",
    reminded: "நினைவூட்டல் அமைக்கப்பட்டது ✓",
    mark_done: "முடிந்ததாக குறி",
    todo_filter_all: "அனைத்தும்",
    todo_filter_upcoming: "வரவிருப்பவை",
    todo_filter_done: "முடிந்தவை",
    add_a_task: "+ பணி சேர்",
    or_label: "அல்லது",
    checked_for_you: "உங்களுக்காகச் சரிபார்த்துவிட்டோம்.",
    eligible_banner_sub: "நீங்கள் தகுதியுள்ள {count} சலுகைகள்.",
    in_simple_words: "எளிய வார்த்தைகளில்...",
    key_information: "முக்கிய தகவல்",
    delete_todo: "பணியை நீக்கு",
    delete_todo_confirm_title: "இந்தப் பணியை நீக்கவா?",
    delete_todo_confirm_sub: "இது \"{title}\" என்பதை உங்கள் செய்ய வேண்டிய பட்டியலில் இருந்து நீக்கும்.",
    delete_todo_confirm_btn: "ஆம், நீக்கு",
    deleted_todo_toast: "பணி நீக்கப்பட்டது",
    hl_open: "இப்போது திறந்துள்ளது",
    hl_closed: "இப்போது மூடப்பட்டுள்ளது",
    hl_always: "24 மணி நேரமும்",
    official_site: "அதிகாரப்பூர்வ இணையதளத்தைத் திற",
    official_site_note: "அரசாங்க அதிகாரப்பூர்வ இணையதளம்",
    next_recurring_toast: "முடிந்தது! அடுத்தது {date} க்கு சேர்க்கப்பட்டது",
    next_recurring_hidden_toast: "முடிந்தது! அடுத்தது {date} அன்று. {show} முதல் இங்கே தோன்றும்.",
    delete_todo_error: "பணியை நீக்க முடியவில்லை",
    say_new_todo: "புதிய பணியைச் சொல்லுங்கள்",
    remind_modal_title: "நினைவூட்டல் அமைக்கவும்",
    remind_now: "🔔 இப்போதே நினைவூட்டு (டெமோ)",
    remind_10s: "⏱ 10 வினாடிகளில் நினைவூட்டு",
    remind_tomorrow: "📅 நாளை காலை 9:00 மணிக்கு",
    remind_now_val: "இப்போது (டெமோ)",
    remind_10s_val: "10 வினாடிகளில்",
    remind_tomorrow_val: "நாளை 9:00 AM",
    reminder_off_toast: "நினைவூட்டல் அணைக்கப்பட்டது",
    notification_set_toast: "நினைவூட்டல் அமைக்கப்பட்டது: {label}",
    marked_done_toast: "முடிந்ததாக குறிக்கப்பட்டது!",
    moved_back_toast: "அடுத்து வருபவைக்கு மாற்றப்பட்டது",
    todo_added_toast: "உங்கள் பட்டியலில் சேர்க்கப்பட்டது!",
    todo_add_error: "பணியைச் சேர்க்க முடியவில்லை",
    todo_network_error: "இணையப் பிழை: பணியைச் சேர்க்க முடியவில்லை",
    others_title: "மற்றவை",
    others_spoken: "மற்றவை பட்டி. கடிதம் ஸ்கேன், செய்ய வேண்டியவை, என் சலுகைகள், {name} சுயவிவரம், அல்லது உதவி எண்ணை அழைக்கவும்.",
    others_todo_sub: "{count} வரவிருக்கும் பரிசோதனை / பணி · நினைவூட்டல் அனுப்பும்",
    others_benefits_sub: "GovBenefits, MediHealth & CHAS தகுதி",
    singpass_synced: "Singpass இணைக்கப்பட்டது",
    my_benefits: "என் சலுகைகள்",
    my_benefits_sub: "CHAS, CPF LIFE, Pioneer, வவுச்சர்கள்",
    my_profile: "என் சுயவிவரம்",
    scan_letter: "கடிதத்தை ஸ்கேன் செய்",
    scan_letter_sub: "புகைப்படம் எடுத்து விளக்கம் கேளுங்கள்",
    talk_person: "உதவி எண்ணை அழைக்கவும்",
    singpass_auto_checked: "Singpass தானியங்கி சரிபார்ப்பு",
    schemes_applicable: "{count} திட்டங்கள் பொருந்தும்",
    tab_all: "அனைத்தும்",
    tab_govbenefits: "GovBenefits",
    tab_medihealth: "MediHealth",
    tab_chas: "CHAS",
    benefit_subsidy: "சலுகை / மானியம்",
    eligible_now: "இப்போது தகுதி உள்ளது",
    check_label: "சரிபார்",
    how_to_claim: "பெறுவது எப்படி",
    add_todo_short: "பட்டியல் சேர்",
    read_short: "🔊 படி",
    hotlines_title: "உதவி எண்கள்",
    hotlines_sub: "AIC / மூத்தோர் அலுவலகம், CPF, CHAS மற்றும் பல",
    call_prefix: "📞 {num} அழைக்கவும்",
    got_it: "புரிந்தது",
    benefits_spoken_intro: "என் சலுகைகள். உங்கள் Singpass விவரப்படி {count} திட்டங்களுக்குத் தகுதி உள்ளது.",
    need_help: "உதவி தேவையா?",
    ask_benefits: "என் சலுகைகள் பற்றி கேள்",
    my_health: "என் உடல்நலம்",
    verified: "சரிபார்க்கப்பட்டது",
    gender: "பாலினம்",
    age: "வயது",
    marital_status: "திருமண நிலை",
    occupation: "தொழில்",
    home_label: "வீடு",
    profile_benefits_sub: "GovBenefits, MediHealth & CHAS தகுதியைப் பார்க்கவும்",
    update_details: "தவறு உள்ளதா? விவரங்களை மாற்று",
    benefits_checked_line: "உங்கள் Singpass விவரங்களுடன் சரிபார்க்கப்பட்டது · {count} திட்டங்கள்",
    benefits_total_lead: "இந்த ஆண்டு நீங்கள் பெறுவது சுமார்",
    benefits_total_cash: "{amount} ரொக்கம்",
    benefits_total_extra: "மேலும் MediSave நிரப்புதல் மற்றும் மருந்தகத் தள்ளுபடிகள்",
    benefits_todo_heading: "நீங்கள் செய்ய வேண்டியவை · {count}",
    benefits_todo_none: "இப்போது நீங்கள் செய்ய வேண்டியது எதுவும் இல்லை.",
    benefits_cards_heading: "மருந்தகத்தில் இந்த அட்டைகளைக் காட்டுங்கள்",
    benefits_auto_heading: "தானாகவே கிடைக்கும் · எதுவும் செய்ய வேண்டாம்",
    benefits_auto_show: "அனைத்து {count} பார்க்கத் தட்டவும்",
    benefits_auto_hide: "மறைக்கத் தட்டவும்",
    benefits_auto_next: "அடுத்து: {title}, {when}",
    show_me_how: "எப்படி என்று காட்டு",
    benefits_in_todo: "பட்டியலில் உள்ளது ✓",
    benefits_remind_note: "இது உங்கள் பட்டியலிலும் சேர்க்கப்படும்.",
    remind_on_day: "📆 அன்றைய நாளில் ({date})",
    benefits_reminder_toast: "நினைவூட்டல் அமைக்கப்பட்டது. பட்டியலில் சேர்க்கப்பட்டது.",
    card_show_title: "இதை கவுண்டரில் காட்டுங்கள்",
    card_show_note: "மருந்தகம் தள்ளுபடியை உங்கள் கட்டணத்தில் கழிக்கும். NRIC-யும் கொண்டு வாருங்கள்.",
    cash_cpf: "CPF LIFE",
    cash_cdc: "CDC",
    cash_gstv: "GST வவுச்சர்",
    cash_bonus: "மூத்தோர் போனஸ்",
    others_benefits_todo: "நீங்கள் {count} விஷயங்கள் செய்ய வேண்டும்",
    others_benefits_todo_one: "நீங்கள் 1 விஷயம் செய்ய வேண்டும்",
    profile_benefits_total: "இந்த ஆண்டு சுமார் {amount} ரொக்கம்",
    switch_sign_out: "கணக்கு மாற்று / Singpass வெளியேறு",
    signed_out_toast: "Singpass-லிருந்து வெளியேறியது",
    logout_error_toast: "இப்போது வெளியேற முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
    edit_profile_title: "விவரங்களை மாற்று",
    field_full_name: "முழு பெயர்",
    field_call_you: "GanMa உங்களை எப்படி அழைக்க வேண்டும்?",
    field_age: "வயது",
    field_gender: "பாலினம்",
    gender_male: "ஆண்",
    gender_female: "பெண்",
    field_marital: "திருமண நிலை",
    field_occupation: "தொழில்",
    field_home: "வீடு",
    field_health: "உடல்நல நிலைகள் (காமாவால் பிரிக்கவும்)",
    save: "சேமி",
    profile_updated_toast: "சுயவிவரம் புதுப்பிக்கப்பட்டது!",
    profile_update_error: "சுயவிவரத்தைப் புதுப்பிக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
    you_asked: "நீங்கள் கேட்டது",
    top_benefits_ranked: "உங்களுக்கான சிறந்த சலுகைகள்",
    useful_contacts: "பயனுள்ள எண்கள் (அழைக்க தட்டவும்)",
    eligible_short: "தகுதி உள்ளது",
    ask_another: "மற்றொரு கேள்வி கேள்",
    ask_repeat_btn: "மீண்டும் சொல்லவும்",
    type_placeholder: "அல்லது உங்கள் கேள்வியை தட்டச்சு செய்க...",
    thinking_toast: "GanMa சிந்திக்கிறது...",
    could_not_reach: "தற்போது GanMa-ஐத் தொடர்பு கொள்ள முடியவில்லை.",
    default_question: "எனக்கு என்ன சலுகைகள் கிடைக்கும்?",
    voice_say_todo: "உங்கள் புதிய பணியைச் சொல்லுங்கள்",
    voice_listening: "நான் கேட்கிறேன், {name}",
    voice_speak_or_type: "இப்போது பேசுங்கள், அல்லது கீழே தட்டச்சு செய்யுங்கள்.",
    voice_listening_state: "நான் கேட்கிறேன்...",
    voice_starting_title: "ஒலிவாங்கியைத் தயாரிக்கிறது...",
    voice_requesting_mic: "ஒலிவாங்கி அனுமதி கோரப்படுகிறது...",
    voice_hold_release: "கேள்வியை அனுப்ப விடுங்கள்.",
    voice_hold_again: "அனுமதி இன்னும் கோரப்படுகிறது. தயாரானதும் முகப்பு மைக்கை மீண்டும் அழுத்திப் பிடிக்கவும்.",
    voice_error_title: "ஒலிவாங்கி கிடைக்கவில்லை",
    voice_permission_denied: "ஒலிவாங்கி அணுகல் தடுக்கப்பட்டுள்ளது. உலாவி அல்லது சாதன அமைப்புகளில் அனுமதித்து மீண்டும் முயற்சிக்கவும்.",
    voice_mic_not_found: "ஒலிவாங்கி கிடைக்கவில்லை. ஒன்றை இணைக்கவும் அல்லது கேள்வியைத் தட்டச்சு செய்யவும்.",
    voice_mic_busy: "ஒலிவாங்கி வேறொரு பயன்பாட்டில் உள்ளது. அதை மூடி மீண்டும் முயற்சிக்கவும்.",
    voice_mic_secure: "ஒலிவாங்கிக்கு HTTPS, localhost மற்றும் உலாவி அனுமதி தேவை.",
    voice_record_too_short: "சரியாகக் கேட்கவில்லை. சிறிது நேரம் கூடுதலாக அழுத்திப் பேசி மீண்டும் முயற்சிக்கவும்.",
    voice_todo_details_ready: "பணி விவரங்கள் நிரப்பப்பட்டன. சேர்ப்பதற்கு முன் சரிபார்த்து திருத்தவும்.",
    voice_todo_parse_error: "பணி விவரங்களை ஒழுங்குபடுத்த முடியவில்லை. பணி, நேரம், இடத்தை நீங்களே உள்ளிடவும்.",
    voice_stop_and_send: "நிறுத்தி அனுப்பு",
    voice_cancel_assistant: "ரத்து செய்",
    voice_processing_state: "உங்களுக்காகப் பார்க்கிறேன்...",
    voice_answer_title: "இதைக் கண்டறிந்தேன்",
    voice_confirm_todo_title: "இந்த நினைவூட்டலைச் சேர்க்கவா?",
    voice_confirm_todo: "ஆம், நினைவூட்டலைச் சேர்",
    voice_confirm_todo_prompt: "{title} என்பதை நினைவூட்டலாகச் சேர்க்கவா?",
    voice_todo_cancelled: "சரி, அந்த நினைவூட்டலைச் சேர்க்கமாட்டேன்.",
    voice_replay: "மீண்டும் படி",
    voice_stop_reading: "வாசிப்பதை நிறுத்து",
    voice_ask_again: "மற்றொரு கேள்வி கேள்",
    voice_try_again: "மீண்டும் முயற்சி செய்",
    voice_global_no_mic: "ஒலிவாங்கி கிடைக்கவில்லை. கீழே உங்கள் கேள்வியைத் தட்டச்சு செய்யலாம்.",
    voice_global_mic_error: "ஒலிவாங்கியைத் தொடங்க முடியவில்லை. மீண்டும் முயற்சி செய்யவும் அல்லது கீழே தட்டச்சு செய்யவும்.",
    voice_no_mic: "இந்த உலாவியில் குரல் உள்ளீடு கிடைக்கவில்லை. கீழே உள்ள பதிவு விருப்பத்தை முயற்சிக்கவும் அல்லது விசைப்பலகை குரல் உள்ளீட்டைப் பயன்படுத்தவும்.",
    voice_todo_placeholder: "எ.கா. பாலிகிளினிக்கில் மருந்து வாங்கு",
    voice_ask_placeholder: "எ.கா. எனக்கு என்ன சலுகைகள் கிடைக்கும்?",
    voice_record_audio: "குரலைப் பதிவு செய்",
    voice_stop_audio: "நிறுத்தி உரையாக மாற்று",
    voice_record_notice: "பேசி முடித்ததும் மைக் அல்லது நிறுத்து என்பதைத் தட்டவும்.",
    voice_recording: "பதிவு செய்கிறது. பேசி முடித்ததும் நிறுத்தவும்.",
    voice_transcribing: "பதிவை உரையாக மாற்றுகிறது...",
    voice_transcript_ready: "மாற்றிய உரை கீழே சேர்க்கப்பட்டது. அனுப்பும் முன் சரிபார்க்கவும்.",
    voice_record_unsupported: "இந்தச் சாதனத்தில் ஒலிப் பதிவு ஆதரிக்கப்படவில்லை. விசைப்பலகை குரல் உள்ளீட்டைப் பயன்படுத்தவும்.",
    voice_transcription_unavailable: "இணைய உரைமாற்று அமைக்கப்படவில்லை. விசைப்பலகை குரல் உள்ளீட்டைப் பயன்படுத்தவும்.",
    voice_transcription_failed: "ஒலியை உரையாக மாற்ற முடியவில்லை. மீண்டும் முயற்சிக்கவும் அல்லது கீழே தட்டச்சு செய்யவும்.",
    voice_when: "எப்போது",
    voice_where: "எங்கே",
    voice_tomorrow: "நாளை",
    voice_add_todo: "பட்டியலில் சேர்",
    voice_ask_ganma: "GanMa-விடம் கேள்",
    voice_no_speech: "மீண்டும் சொல்ல முடியுமா? சரியாகக் கேட்கவில்லை. இளஞ்சிவப்பு மைக்கைத் தட்டி மீண்டும் பேசவும் அல்லது கீழே தட்டச்சு செய்யவும்.",
    voice_mic_error: "Safari-யில் நேரடி குரல் உள்ளீட்டைத் தொடங்க முடியவில்லை. மைக் அனுமதிக்கு கீழே உள்ள 'குரலைப் பதிவு செய்' என்பதைத் தட்டவும் அல்லது விசைப்பலகை மைக்கைப் பயன்படுத்தவும்.",
    voice_unsupported: "இந்த உலாவியில் குரல் வாசிப்பு ஆதரிக்கப்படவில்லை.",
    scan_sub: "கடிதத்தை தட்டையாக வைத்து மேலே போனைப் பிடியுங்கள்.",
    fit_box: "முழு கடிதத்தையும் கட்டத்திற்குள் வைக்கவும்",
    take_photo: "புகைப்படம் எடு",
    snap_photo: "புகைப்படம் எடு",
    upload_photo_file: "படக் கோப்பைப் பதிவேற்று",
    camera_ready: "கடிதத்தைக் காட்டி புகைப்படம் எடு என்பதைத் தட்டவும்.",
    choose_photos: "படங்களில் இருந்து தேர்வு செய்",
    try_sample_label: "ஸ்கேன் செய்த கடிதப் பதிவுகள்",
    scan_history_empty: "இன்னும் ஸ்கேன் பதிவுகள் இல்லை. மேலே புகைப்படம் எடுக்கவும் அல்லது கோப்பைத் தேர்ந்தெடுக்கவும்; உங்கள் பதிவுகள் இங்கே சேமிக்கப்படும்.",
    scan_history_delete: "ஸ்கேன் பதிவை நீக்கு",
    scan_history_deleted: "ஸ்கேன் பதிவு நீக்கப்பட்டது",
    review_scanned_letter: "கடிதத்தைச் சரிபார்த்து தொடர் நடவடிக்கை எடு",
    reading_letter: "கடிதம் படிக்கப்படுகிறது...",
    reading_your_letter: "உங்கள் கடிதம் படிக்கப்படுகிறது...",
    translating_letter: "கடிதத்தைத் தமிழில் மொழிபெயர்க்கிறது...",
    letter_translate_failed: "மன்னிக்கவும், இந்தக் கடிதத்தை இப்போது மொழிபெயர்க்க முடியவில்லை, எனவே அதன் மூல மொழியில் காட்டப்படுகிறது.",
    scan_sample_err: "மாதிரி கடிதத்தை ஸ்கேன் செய்ய முடியவில்லை.",
    scan_upload_err: "கடிதத்தைப் படிக்க முடியவில்லை.",
    upload_failed: "பதிவேற்றம் தோல்வி.",
    scan_another: "மற்றொரு கடிதம் ஸ்கேன் செய்",
    what_says: "கடிதம் சொல்வது",
    read_to_me: "எனக்குப் படித்துக் காட்டு",
    from_label: "அனுப்புநர்",
    dated_label: "தேதி",
    letter_type_label: "கடித வகை",
    important_label: "முக்கியம்:",
    safety_check: "பாதுகாப்பு சோதனை",
    in_short: "சுருக்கமாக",
    what_to_do: "நீங்கள் செய்ய வேண்டியது",
    add_to_todo: "செய்ய வேண்டியதில் சேர்",
    ask_about_it: "இதைப் பற்றி கேள்",
    ask_about_letter_query: "இந்தக் கடிதத்திற்கு நான் என்ன செய்ய வேண்டும்?",
    see_photo: "கடிதப் படத்தைப் பார்",
    photo_of_letter: "கடிதத்தின் படம்",
    no_preview: "பட முன்னோட்டம் இல்லை.",
    close: "மூடு",
    get_help_phone: "தொலைபேசி உதவி",
    tap_call: "அழைக்க எண்ணைத் தட்டவும்.",
    emergency_heading: "அவசரம்",
    care_seniors_heading: "மூத்தோர் பராமரிப்பு",
    other_support_heading: "மற்ற உதவிகள்",
    toll_free_note: "வீட்டுத் தொலைபேசியிலிருந்து 1800 எண்கள் இலவசம். மொபைலில் கட்டணம் ஏற்படலாம்.",
    hotlines_spoken: "தொலைபேசி உதவி. அவசர ஆம்புலன்ஸ் அல்லது தீயணைப்பு 995, காவல்துறை 999, அவசரமில்லாத ஆம்புலன்ஸ் 1777. மூத்தோர் பராமரிப்பு AIC 1800 650 6060.",
    call_confirm_prefix: "{name}-ஐ அழைக்கவா?",
    call_now: "இப்போது அழை",
    cancel: "ரத்து செய்",
    letter_speech_from: "{sender} அனுப்பிய கடிதம்.",
    letter_speech_warning: "எச்சரிக்கை. {label}.",
    letter_speech_main: "முக்கிய தகவல்: {summary}",
    letter_speech_important: "முக்கியம்: {important}",
    letter_speech_steps_intro: "நீங்கள் செய்ய வேண்டியவை:",
    letter_speech_step: "படி {num}: {step}",
    voice_permission_help: "குறிப்பு: உலாவி முகவரிப் பட்டியில் உள்ள பூட்டு அல்லது 'AA' ஐகானைத் தட்டி மைக்ரோபோனை அனுமதிக்கவும், அல்லது மேலே தட்டச்சு செய்யவும்.",
    voice_countdown_left: "கேட்கிறது ({sec} வினாடிகள்) — பேசி முடித்ததும் நிறுத்துங்கள்",
  },
};

const DATA_TERM_MAP = {
  zh: {
    "Pioneer Generation": "建国一代",
    "Merdeka Generation": "立国一代",
    "Male": "男",
    "Female": "女",
    "Single": "单身",
    "Married": "已婚",
    "Retired": "已退休",
    "2-room flat": "二房式组屋",
    "3-room flat": "三房式组屋",
    "4-room flat": "四房式组屋",
    "High cholesterol": "高胆固醇",
    "High blood pressure": "高血压",
    "Diabetes": "糖尿病",
    "Health check-up for 3 highs": "“三高”健康检查",
    "Every 6 months": "每6个月一次",
    "Daily": "每天",
    "Weekly": "每周",
    "Monthly": "每月",
    "Every 2 weeks": "每两周",
    "Every 3 months": "每3个月",
    "Every year": "每年",
    "One-time": "一次性",
    "Dental": "牙科",
    "Health": "健康",
    "Check-up": "体检",
    "Bill": "账单",
    "Dental check-up": "牙科检查",
    "Dental appointment": "看牙医",
    "Dental clinic": "牙科诊所",
    "Nanyang Polyclinic": "南洋综合诊疗所",
    "Toa Payoh Polyclinic": "大巴窑综合诊疗所",
    "Polyclinic": "综合诊疗所",
    "Soon": "近期",
    "Tomorrow": "明天",
    "Recently": "最近",
    "Now (Demo)": "立即（演示）",
    "In 10 seconds": "10秒后",
    "Tomorrow 9:00 AM": "明天上午 9:00",
    "Scheduled": "已安排",
    "To confirm": "待确认",
    "Uncle Teo": "张伯伯",
    "Auntie Mei Ling": "陈阿姨",
    "Ambulance / Fire": "救护车 / 消防",
    "Police": "警察",
    "Non-emergency ambulance": "非紧急救护车",
    "Not urgent, but need a ride to hospital": "情况不紧急，但需要送往医院",
    "AIC & Silver Generation Office": "护联中心（AIC）与银发族办事处",
    "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.": "协助居家护理、疗养、乐龄中心及各项补助。提供英语、华语、马来语、淡米尔语服务。",
    "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm": "周一至周五 上午8:30–晚上8:30 · 周六 上午8:30–下午4:00",
    "CPF Board": "公积金局（CPF）",
    "CPF LIFE payouts": "CPF LIFE 终身入息查询",
    "CHAS": "社保援助计划（CHAS）",
    "CHAS card, clinic subsidies": "CHAS卡与诊所津贴",
    "GovBenefits": "政府补助热线（GovBenefits）",
    "GST Voucher, Pioneer Generation": "消费税补助券、建国一代配套",
    "CDC Vouchers": "社理会邻里购物券（CDC）",
    "Claiming and using vouchers": "购物券领取与使用说明",
    "ComCare": "社区关怀基金（ComCare）",
    "Short of money for daily needs": "日常开销面对困难时求助",
    "ScamShield Helpline": "反诈骗热线（ScamShield）",
    "Not sure if a call or message is a scam": "不确定电话或短信是不是诈骗",
    "Samaritans of Singapore": "新加坡援人协会（SOS）",
    "Feeling down and need to talk · 24 hours": "心情低落需要倾诉 · 24小时服务",
    "24 hours, every day": "每天24小时",
    "Mon–Fri 8.30am–5.30pm · Closed on public holidays": "周一至周五 上午8:30–下午5:30 · 公共假期休息",
    "Mon–Fri 8.30am–6pm · Closed on public holidays": "周一至周五 上午8:30–傍晚6:00 · 公共假期休息",
    "Every day 8am–6pm · Closed on public holidays": "每天 上午8:00–傍晚6:00 · 公共假期休息",
    "Every day 7am–midnight": "每天 上午7:00–午夜12:00",
    "From": "来自",
    "Dated": "日期",
    "Type of letter": "信件类型",
    "Amount": "金额",
    "File": "文件",
    "Image": "图片",
    "When": "时间",
    "Time": "时间",
    "Location": "地点",
    "Contact": "联系方式",
    "Deadline": "截止日期",
    "Scanned Letter": "扫描信件",
    "Official letter": "正式信件",
    "Notice": "通知",
    "Appointment notice": "预约通知",
    "Benefit notice": "福利补助通知",
    "Potential Scam Warning": "疑似诈骗警示",
    "Verify Before Acting": "行动前请核实",
    "Verify Sender": "请核实寄件人",
    "Looks Like Clinic Notice": "看似诊所/医院通知",
    "High Scam Risk — Do Not Click": "高风险诈骗——切勿点击",
    "Verify Billing Party": "核实收款机构",
    "Benefit / Voucher Notice": "福利与购物券通知",
    "Manual Verification Recommended": "建议人工核对确认",
    "Verified": "已核实",
    "Double-check phone numbers and official .gov.sg websites.": "请仔细核对联系电话和官方 .gov.sg 网站。",
    "Read the summary carefully and check the date or amount listed.": "仔细阅读摘要并核对日期或金额。",
    "Bring your NRIC and this letter if you need to visit a counter.": "如需前往柜台办理，请携带身份证和此信件。",
    "Tap 'Add to To-Do' below if you want a reminder.": "如需提醒，可点击下方“加入待办”。",
    "Check any deadline or official phone number shown on the letter.": "请核对信件上的截止日期和官方联系电话。",
    "Account Number": "账户号码",
    "Total Amount Due": "应付总额",
    "Total Amount": "总金额",
    "Amount Due": "应付金额",
    "Due Date": "截止付款日期",
    "Billing Period": "账单周期",
    "Statement Date": "账单日期",
    "Current Charges": "本期费用",
    "Subtotal": "小计",
    "Electricity Bill": "电费账单",
    "Water Bill": "水费账单",
    "Utility Bill": "水电费账单",
    "Utilities Bill": "水电费账单",
    "Medical Bill": "医疗账单",
    "Hospital Bill": "医院账单",
  },
  ms: {
    "Pioneer Generation": "Generasi Perintis",
    "Merdeka Generation": "Generasi Merdeka",
    "Male": "Lelaki",
    "Female": "Perempuan",
    "Single": "Bujang",
    "Married": "Berkahwin",
    "Retired": "Bersara",
    "2-room flat": "Flat 2 bilik",
    "3-room flat": "Flat 3 bilik",
    "4-room flat": "Flat 4 bilik",
    "High cholesterol": "Kolesterol tinggi",
    "High blood pressure": "Darah tinggi",
    "Diabetes": "Kencing manis",
    "Health check-up for 3 highs": "Pemeriksaan kesihatan 3 serangkai",
    "Every 6 months": "Setiap 6 bulan",
    "Daily": "Setiap hari",
    "Weekly": "Setiap minggu",
    "Monthly": "Setiap bulan",
    "Every 2 weeks": "Setiap 2 minggu",
    "Every 3 months": "Setiap 3 bulan",
    "Every year": "Setiap tahun",
    "One-time": "Sekali sahaja",
    "Dental": "Pergigian",
    "Health": "Kesihatan",
    "Check-up": "Pemeriksaan",
    "Bill": "Bil",
    "Dental check-up": "Pemeriksaan pergigian",
    "Dental appointment": "Temujanji doktor gigi",
    "Dental clinic": "Klinik pergigian",
    "Nanyang Polyclinic": "Poliklinik Nanyang",
    "Toa Payoh Polyclinic": "Poliklinik Toa Payoh",
    "Polyclinic": "Poliklinik",
    "Soon": "Tidak lama lagi",
    "Tomorrow": "Esok",
    "Recently": "Baru-baru ini",
    "Now (Demo)": "Sekarang (Demo)",
    "In 10 seconds": "Dalam 10 saat",
    "Tomorrow 9:00 AM": "Esok 9:00 PG",
    "Scheduled": "Dijadualkan",
    "To confirm": "Untuk disahkan",
    "Uncle Teo": "Pak Cik Teo",
    "Auntie Mei Ling": "Mak Cik Mei Ling",
    "Ambulance / Fire": "Ambulans / Bomba",
    "Police": "Polis",
    "Non-emergency ambulance": "Ambulans bukan kecemasan",
    "Not urgent, but need a ride to hospital": "Tidak kecemasan, tetapi perlu ke hospital",
    "AIC & Silver Generation Office": "AIC & Pejabat Generasi Perak",
    "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.": "Bantuan penjagaan di rumah, kejururawatan, pusat warga emas & skim bantuan. Bahasa Inggeris, Cina, Melayu, Tamil.",
    "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm": "Isn–Jum 8.30 pagi–8.30 malam · Sab 8.30 pagi–4 petang",
    "CPF Board": "Lembaga CPF",
    "CPF LIFE payouts": "Bayaran CPF LIFE",
    "CHAS": "CHAS",
    "CHAS card, clinic subsidies": "Kad CHAS & subsidi klinik",
    "GovBenefits": "GovBenefits",
    "GST Voucher, Pioneer Generation": "Baucar GST & Generasi Perintis",
    "CDC Vouchers": "Baucar CDC",
    "Claiming and using vouchers": "Cara menuntut & guna baucar",
    "ComCare": "ComCare",
    "Short of money for daily needs": "Kekurangan wang untuk keperluan harian",
    "ScamShield Helpline": "Talian ScamShield",
    "Not sure if a call or message is a scam": "Tidak pasti sama ada panggilan atau mesej itu penipuan",
    "Samaritans of Singapore": "Samaritans of Singapore (SOS)",
    "Feeling down and need to talk · 24 hours": "Berasa murung dan perlukan teman berbual · 24 jam",
    "24 hours, every day": "24 jam, setiap hari",
    "Mon–Fri 8.30am–5.30pm · Closed on public holidays": "Isn–Jum 8.30 pagi–5.30 petang · Tutup pada cuti umum",
    "Mon–Fri 8.30am–6pm · Closed on public holidays": "Isn–Jum 8.30 pagi–6 petang · Tutup pada cuti umum",
    "Every day 8am–6pm · Closed on public holidays": "Setiap hari 8 pagi–6 petang · Tutup pada cuti umum",
    "Every day 7am–midnight": "Setiap hari 7 pagi–12 tengah malam",
    "From": "Daripada",
    "Dated": "Tarikh",
    "Type of letter": "Jenis surat",
    "Amount": "Jumlah",
    "File": "Fail",
    "Image": "Gambar",
    "When": "Bila",
    "Time": "Masa",
    "Location": "Lokasi",
    "Contact": "Hubungan",
    "Deadline": "Tarikh akhir",
    "Scanned Letter": "Surat Diimbas",
    "Official letter": "Surat rasmi",
    "Notice": "Notis",
    "Appointment notice": "Notis janji temu",
    "Benefit notice": "Notis bantuan",
    "Potential Scam Warning": "Amaran Penipuan",
    "Verify Before Acting": "Sahkan Sebelum Bertindak",
    "Verify Sender": "Sahkan Pengirim",
    "Looks Like Clinic Notice": "Kelihatan Seperti Notis Klinik",
    "High Scam Risk — Do Not Click": "Risiko Penipuan Tinggi — Jangan Tekan",
    "Verify Billing Party": "Sahkan Pihak Bil",
    "Benefit / Voucher Notice": "Notis Bantuan / Baucar",
    "Manual Verification Recommended": "Semakan Manual Disyorkan",
    "Verified": "Disahkan",
    "Double-check phone numbers and official .gov.sg websites.": "Semak semula nombor telefon dan laman web rasmi .gov.sg.",
    "Read the summary carefully and check the date or amount listed.": "Baca ringkasan dengan teliti dan semak tarikh atau jumlah tertera.",
    "Bring your NRIC and this letter if you need to visit a counter.": "Bawa NRIC dan surat ini jika perlu ke kaunter.",
    "Tap 'Add to To-Do' below if you want a reminder.": "Tekan 'Tambah ke Senarai Tugas' di bawah jika mahu peringatan.",
    "Check any deadline or official phone number shown on the letter.": "Semak tarikh akhir dan nombor rasmi pada surat.",
    "Account Number": "Nombor Akaun",
    "Total Amount Due": "Jumlah Perlu Dibayar",
    "Total Amount": "Jumlah Keseluruhan",
    "Amount Due": "Jumlah Perlu Dibayar",
    "Due Date": "Tarikh Akhir Bayaran",
    "Billing Period": "Tempoh Bil",
    "Statement Date": "Tarikh Penyata",
    "Current Charges": "Caj Semasa",
    "Subtotal": "Jumlah Kecil",
    "Electricity Bill": "Bil Elektrik",
    "Water Bill": "Bil Air",
    "Utility Bill": "Bil Utiliti",
    "Utilities Bill": "Bil Utiliti",
    "Medical Bill": "Bil Perubatan",
    "Hospital Bill": "Bil Hospital",
  },
  ta: {
    "Pioneer Generation": "முன்னோடி தலைமுறை",
    "Merdeka Generation": "மெர்டேக்கா தலைமுறை",
    "Male": "ஆண்",
    "Female": "பெண்",
    "Single": "திருமணமாகாதவர்",
    "Married": "திருமணமானவர்",
    "Retired": "ஓய்வு பெற்றவர்",
    "2-room flat": "2-அறை வீடு",
    "3-room flat": "3-அறை வீடு",
    "4-room flat": "4-அறை வீடு",
    "High cholesterol": "அதிக கொலஸ்ட்ரால்",
    "High blood pressure": "உயர் இரத்த அழுத்தம்",
    "Diabetes": "சர்க்கரை நோய்",
    "Health check-up for 3 highs": "3 உயர்நிலை உடல்நலப் பரிசோதனை",
    "Every 6 months": "6 மாதங்களுக்கு ஒருமுறை",
    "Daily": "தினமும்",
    "Weekly": "வாரந்தோறும்",
    "Monthly": "மாதந்தோறும்",
    "Every 2 weeks": "2 வாரங்களுக்கு ஒருமுறை",
    "Every 3 months": "3 மாதங்களுக்கு ஒருமுறை",
    "Every year": "வருடந்தோறும்",
    "One-time": "ஒரு முறை",
    "Dental": "பல் மருத்துவம்",
    "Health": "உடல்நலம்",
    "Check-up": "பரிசோதனை",
    "Bill": "பில்",
    "Dental clinic": "பல் மருத்துவமனை",
    "Nanyang Polyclinic": "நன்யாங் பாலிகிளினிக்",
    "Toa Payoh Polyclinic": "தோ பாயோ பாலிகிளினிக்",
    "Polyclinic": "பாலிகிளினிக்",
    "Soon": "விரைவில்",
    "Tomorrow": "நாளை",
    "Recently": "சமீபத்தில்",
    "Now (Demo)": "இப்போது (டெமோ)",
    "In 10 seconds": "10 வினாடிகளில்",
    "Tomorrow 9:00 AM": "நாளை 9:00 AM",
    "Scheduled": "திட்டமிடப்பட்டது",
    "To confirm": "உறுதிப்படுத்த வேண்டும்",
    "Uncle Teo": "மாமா தியோ",
    "Auntie Mei Ling": "அத்தை மெய் லிங்",
    "Ambulance / Fire": "ஆம்புலன்ஸ் / தீயணைப்பு",
    "Police": "காவல்துறை",
    "Non-emergency ambulance": "அவசரமில்லாத ஆம்புலன்ஸ்",
    "Not urgent, but need a ride to hospital": "அவசரமில்லை, ஆனால் மருத்துவமனைக்குச் செல்ல வேண்டும்",
    "AIC & Silver Generation Office": "AIC & மூத்தோர் தலைமுறை அலுவலகம்",
    "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.": "வீட்டுப் பராமரிப்பு, செவிலியர் உதவி, மூத்தோர் மையங்கள் மற்றும் திட்டங்களுக்கான உதவி. ஆங்கிலம், சீனம், மலாய், தமிழ்.",
    "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm": "திங்கள்–வெள்ளி காலை 8.30–இரவு 8.30 · சனி காலை 8.30–மாலை 4",
    "CPF Board": "CPF வாரியம்",
    "CPF LIFE payouts": "CPF LIFE தொகை விவரம்",
    "CHAS": "CHAS",
    "CHAS card, clinic subsidies": "CHAS அட்டை, கிளினிக் மானியம்",
    "GovBenefits": "GovBenefits",
    "GST Voucher, Pioneer Generation": "GST வவுச்சர், முன்னோடி தலைமுறை",
    "CDC Vouchers": "CDC வவுச்சர்கள்",
    "Claiming and using vouchers": "வவுச்சர் பெறுதல் & பயன்படுத்துதல்",
    "ComCare": "ComCare",
    "Short of money for daily needs": "தினசரி செலவுகளுக்குப் பண உதவி",
    "ScamShield Helpline": "ScamShield உதவி எண்",
    "Not sure if a call or message is a scam": "அழைப்பு அல்லது செய்தி மோசடியா எனச் சரிபார்க்க",
    "Samaritans of Singapore": "சிங்கப்பூர் சமாரிட்டன்ஸ் (SOS)",
    "Feeling down and need to talk · 24 hours": "மனவருத்தமாக இருந்தால் பேசலாம் · 24 மணி நேரம்",
    "24 hours, every day": "தினமும் 24 மணி நேரம்",
    "Mon–Fri 8.30am–5.30pm · Closed on public holidays": "திங்கள்–வெள்ளி காலை 8.30–மாலை 5.30 · பொது விடுமுறையில் மூடப்படும்",
    "Mon–Fri 8.30am–6pm · Closed on public holidays": "திங்கள்–வெள்ளி காலை 8.30–மாலை 6 · பொது விடுமுறையில் மூடப்படும்",
    "Every day 8am–6pm · Closed on public holidays": "தினமும் காலை 8–மாலை 6 · பொது விடுமுறையில் மூடப்படும்",
    "Every day 7am–midnight": "தினமும் காலை 7–நள்ளிரவு 12",
    "From": "அனுப்புநர்",
    "Dated": "தேதி",
    "Type of letter": "கடித வகை",
    "Amount": "தொகை",
    "File": "கோப்பு",
    "Image": "படம்",
    "When": "எப்போது",
    "Time": "நேரம்",
    "Location": "இடம்",
    "Contact": "தொடர்பு",
    "Deadline": "கடைசி தேதி",
    "Scanned Letter": "ஸ்கேன் செய்த கடிதம்",
    "Official letter": "அதிகாரப்பூர்வ கடிதம்",
    "Notice": "அறிவிப்பு",
    "Appointment notice": "மருத்துவ சந்திப்பு",
    "Benefit notice": "சலுகை அறிவிப்பு",
    "Potential Scam Warning": "மோசடி எச்சரிக்கை",
    "Verify Before Acting": "செயல்படும் முன் சரிபார்க்கவும்",
    "Verify Sender": "அனுப்புநரைச் சரிபார்க்கவும்",
    "Looks Like Clinic Notice": "கிளினிக் அறிவிப்பு போல் உள்ளது",
    "High Scam Risk — Do Not Click": "அதிக மோசடி ஆபத்து — கிளிக் செய்யாதீர்கள்",
    "Verify Billing Party": "பில் அனுப்புநரைச் சரிபார்க்கவும்",
    "Benefit / Voucher Notice": "சலுகை / வவுச்சர் அறிவிப்பு",
    "Manual Verification Recommended": "கைமுறை சரிபார்ப்பு பரிந்துரைக்கப்படுகிறது",
    "Verified": "சரிபார்க்கப்பட்டது",
    "Double-check phone numbers and official .gov.sg websites.": "தொலைபேசி எண்கள் மற்றும் அதிகாரப்பூர்வ .gov.sg இணையதளங்களைச் சரிபார்க்கவும்.",
    "Read the summary carefully and check the date or amount listed.": "சுருக்கத்தைப் படித்து தேதி அல்லது தொகையைச் சரிபார்க்கவும்.",
    "Bring your NRIC and this letter if you need to visit a counter.": "நேரில் செல்ல நேர்ந்தால் NRIC மற்றும் இக்கடிதத்தை எடுத்துச் செல்லவும்.",
    "Tap 'Add to To-Do' below if you want a reminder.": "நினைவூட்டலுக்குக் கீழே உள்ள 'செய்ய வேண்டியதில் சேர்' என்பதைத் தட்டவும்.",
    "Check any deadline or official phone number shown on the letter.": "கடிதத்தில் உள்ள கடைசி தேதி மற்றும் அதிகாரப்பூர்வ எண்ணைச் சரிபார்க்கவும்.",
    "Account Number": "கணக்கு எண்",
    "Total Amount Due": "செலுத்த வேண்டிய மொத்தத் தொகை",
    "Total Amount": "மொத்தத் தொகை",
    "Amount Due": "செலுத்த வேண்டிய தொகை",
    "Due Date": "கடைசி தேதி",
    "Billing Period": "கட்டண காலம்",
    "Statement Date": "அறிக்கை தேதி",
    "Current Charges": "தற்போதைய கட்டணம்",
    "Subtotal": "கூட்டுத்தொகை",
    "Electricity Bill": "மின்சார கட்டண பில்",
    "Water Bill": "தண்ணீர் கட்டண பில்",
    "Utility Bill": "பயன்பாட்டு கட்டண பில்",
    "Utilities Bill": "பயன்பாட்டு கட்டண பில்",
    "Medical Bill": "மருத்துவ கட்டண பில்",
    "Hospital Bill": "மருத்துவமனை பில்",
  },
};

const APP_ROUTES = new Set([
  "login",
  "home",
  "todos",
  "others",
  "benefits",
  "profile",
  "ask",
  "scan",
  "letter-result",
  "hotlines",
]);

const LOGIN_STATE_STORAGE_KEY = "ganma-login-complete";

function hasCompletedLogin() {
  try {
    return window.localStorage.getItem(LOGIN_STATE_STORAGE_KEY) === "true";
  } catch (error) {
    console.error("Unable to read the saved login state.", error);
    return false;
  }
}

function saveLoginState(isLoggedIn) {
  try {
    if (isLoggedIn) {
      window.localStorage.setItem(LOGIN_STATE_STORAGE_KEY, "true");
    } else {
      window.localStorage.removeItem(LOGIN_STATE_STORAGE_KEY);
    }
  } catch (error) {
    console.error("Unable to save the login state.", error);
  }
}

function getInitialRoute(initialData = null) {
  const serverLoggedIn =
    initialData && initialData.auth && typeof initialData.auth.logged_in === "boolean"
      ? initialData.auth.logged_in
      : null;

  if (serverLoggedIn === false) {
    saveLoginState(false);
    return "login";
  }
  if (serverLoggedIn === true) {
    saveLoginState(true);
  } else if (!hasCompletedLogin()) {
    return "login";
  }

  const requestedRoute = window.location.hash.slice(1);
  if (!APP_ROUTES.has(requestedRoute) || requestedRoute === "login") return "home";
  return requestedRoute === "letter-result" ? "scan" : requestedRoute;
}

function readBootstrapJson(datasetKey, fallback) {
  try {
    const shell = document.getElementById("appShell");
    const raw = shell && shell.dataset ? shell.dataset[datasetKey] : "";
    return raw ? JSON.parse(raw) : fallback;
  } catch (error) {
    console.error(`Unable to parse bootstrap ${datasetKey}.`, error);
    return fallback;
  }
}

const initialBootstrapData = window.__INITIAL_STATE__ || readBootstrapJson("initialState", {});
const appState = {
  data: initialBootstrapData,
  samples: window.__SAMPLE_LETTERS__ || readBootstrapJson("sampleLetters", []),
  route: getInitialRoute(initialBootstrapData),
  history: [],
  benefitsAutoOpen: false,
  benefitTab: "all",
  todoFilter: "all",
  askResult: null,
  askHistory: [],
  scannedLetter: null,
  scannedPhotoUrl: null,
  translatingLetter: false,
  // The letter as first scanned: every language switch translates from this, never from a translation.
  letterOriginal: null,
  // True while the original is shown because translation failed (shows a retry banner).
  letterTranslationFailed: false,
  switchingLanguage: false,
  letterLangCache: Object.create(null),
  autoTrCache: { en: Object.create(null), zh: Object.create(null), ms: Object.create(null), ta: Object.create(null) },
  autoTrAttempted: Object.create(null),
  _autoTrSeq: 0,
  _letterSeq: 0,
  speaking: false,
  voiceAssistant: {
    active: false,
    state: "idle",
    toggle: null,
    stop: null,
    cancel: null,
    requestInFlight: false,
    abortController: null,
    returnFocus: null,
  },
  deferredInstallPrompt: null,
  swReg: null,
  pushReady: false,
  textSize: "normal",
};

const TEXT_SIZE_SCALES = {
  normal: "100%",
  large: "115%",
  extraLarge: "130%",
};
const TEXT_SIZE_STORAGE_KEY = "ganma-text-size";
let textSizeSettingsTrigger = null;

function savedTextSizePreference() {
  try {
    const saved = localStorage.getItem(TEXT_SIZE_STORAGE_KEY);
    return Object.prototype.hasOwnProperty.call(TEXT_SIZE_SCALES, saved) ? saved : "normal";
  } catch (error) {
    console.error("Unable to read the saved text-size preference.", error);
    return "normal";
  }
}

function applyTextSizePreference(size, persist = false) {
  const selectedSize = Object.prototype.hasOwnProperty.call(TEXT_SIZE_SCALES, size) ? size : "normal";
  appState.textSize = selectedSize;
  document.documentElement.dataset.textSize = selectedSize;
  document.documentElement.style.setProperty("--text-scale", TEXT_SIZE_SCALES[selectedSize]);

  if (persist) {
    try {
      localStorage.setItem(TEXT_SIZE_STORAGE_KEY, selectedSize);
    } catch (error) {
      console.error("Unable to save the text-size preference.", error);
      showToast(t("text_size_save_error"));
    }
  }
}

function registerPwa() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker
      .register("/sw.js")
      .then((reg) => {
        appState.swReg = reg;
        if ("Notification" in window && Notification.permission === "granted") {
          ensurePushSubscription();
        }
      })
      .catch(() => null);

    navigator.serviceWorker.addEventListener("message", (event) => {
      if (event.data && event.data.type === "GANMA_NAVIGATE" && event.data.route && hasCompletedLogin()) {
        navigate(event.data.route);
      }
    });
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    appState.deferredInstallPrompt = e;
    if (appState.route === "home" || appState.route === "login" || appState.route === "others") render();
  });
}

async function sendTodoNotification(todo, delayMs = 0) {
  const title = `GanMa?! Reminder: ${todo.title}`;
  const body = `Due ${todo.due_date || "soon"} at ${todo.where || "your clinic / counter"}.`;
  const fire = async () => {
    if ("Notification" in window && Notification.permission === "granted") {
      try {
        if (appState.swReg && appState.swReg.showNotification) {
          await appState.swReg.showNotification(title, {
            body,
            icon: "/static/icons/icon-192.png",
            badge: "/static/icons/icon-192.png",
            tag: `todo-${todo.id || ""}`,
            data: { route: "todos" },
          });
          return;
        }
        new Notification(title, { body, icon: "/static/icons/icon-192.png" });
        return;
      } catch (_) {}
    }
    showToast(`Reminder: ${todo.title} (${todo.due_date || "Soon"})`);
  };

  if (delayMs > 0) {
    setTimeout(fire, delayMs);
  } else {
    await fire();
  }
}

// ---------------------------------------------------------------------------
// Background Web Push reminders (Milestone 3.2)
// ---------------------------------------------------------------------------

function urlBase64ToUint8Array(base64String) {
  const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
  const raw = atob(base64);
  return Uint8Array.from(raw, (c) => c.charCodeAt(0));
}

/**
 * Subscribe this phone/browser to push and register it with the server, so
 * reminders arrive even when the app is closed. Safe to call many times.
 * Returns true when push is ready.
 */
function pushKeyMatches(sub, publicKey) {
  try {
    const current = sub && sub.options && sub.options.applicationServerKey;
    if (!current) return true; // browser does not tell us; keep it
    const a = new Uint8Array(current);
    const b = urlBase64ToUint8Array(publicKey);
    if (a.length !== b.length) return false;
    for (let i = 0; i < a.length; i += 1) {
      if (a[i] !== b[i]) return false;
    }
    return true;
  } catch (_) {
    return true;
  }
}

async function ensurePushSubscription() {
  try {
    if (!("serviceWorker" in navigator) || !("PushManager" in window) || !("Notification" in window)) return false;
    if (Notification.permission !== "granted") return false;
    const keyRes = await fetch("/api/push/public-key");
    if (!keyRes.ok) return false;
    const keyData = await keyRes.json();
    if (!keyData.enabled || !keyData.public_key) return false;
    const reg = await navigator.serviceWorker.ready;
    let sub = await reg.pushManager.getSubscription();
    // If the server's push key changed (new folder, new keys), the old
    // subscription is rejected with 401/403. Throw it away and subscribe again.
    if (sub && !pushKeyMatches(sub, keyData.public_key)) {
      try { await sub.unsubscribe(); } catch (_) {}
      sub = null;
    }
    if (!sub) {
      sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(keyData.public_key),
      });
    }
    const res = await fetch("/api/push/subscribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(sub.toJSON()),
    });
    appState.pushReady = res.ok;
    return res.ok;
  } catch (err) {
    console.warn("Push subscription failed:", err);
    appState.pushReady = false;
    return false;
  }
}

const MONTHS_SHORT = { jan: 0, feb: 1, mar: 2, apr: 3, may: 4, jun: 5, jul: 6, aug: 7, sep: 8, oct: 9, nov: 10, dec: 11 };

/** Exact reminder time (ms since epoch) for a remind choice, or null if unknown. */
function computeRemindAtTs(label, delayMs = 0) {
  if (delayMs > 0) return Date.now() + delayMs;
  const text = String(label || "");
  if (/tomorrow/i.test(text)) {
    const d = new Date();
    d.setDate(d.getDate() + 1);
    d.setHours(9, 0, 0, 0);
    return d.getTime();
  }
  // A due date like "15 Jan 2027" or "Friday, 15 January 2027" -> 9:00 AM that day
  const m = text.match(/(\d{1,2})\s+([A-Za-z]{3,})\s+(\d{4})(?:,\s*(\d{1,2}):(\d{2})\s*(AM|PM))?/i);
  if (m) {
    const month = MONTHS_SHORT[m[2].slice(0, 3).toLowerCase()];
    if (month !== undefined) {
      let hour = 9;
      let minute = 0;
      if (m[4]) {
        hour = Number(m[4]) % 12 + (m[6].toUpperCase() === "PM" ? 12 : 0);
        minute = Number(m[5]);
      }
      const d = new Date(Number(m[3]), month, Number(m[1]), hour, minute, 0, 0);
      if (!Number.isNaN(d.getTime())) return d.getTime();
    }
  }
  return null;
}

function t(key, vars = null) {
  const lang = appState.data.language || "en";
  let text = (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  if (vars && typeof vars === "object") {
    Object.entries(vars).forEach(([k, v]) => {
      text = text.replaceAll(`{${k}}`, String(v ?? ""));
    });
  }
  return text;
}

const REVERSE_DATA_TERM_MAP = Object.create(null);
for (const table of Object.values(DATA_TERM_MAP)) {
  for (const [enKey, localizedVal] of Object.entries(table)) {
    if (localizedVal && !(localizedVal in REVERSE_DATA_TERM_MAP)) {
      REVERSE_DATA_TERM_MAP[localizedVal] = enKey;
    }
  }
}

function trData(val) {
  const lang = appState.data.language || "en";
  const str = String(val ?? "");
  if (!str) return str;
  const cached = appState.autoTrCache && appState.autoTrCache[lang] && appState.autoTrCache[lang][str];
  if (cached) return cached;
  const enKey = REVERSE_DATA_TERM_MAP[str] || str;
  if (lang === "en") {
    return (appState.autoTrCache && appState.autoTrCache.en && appState.autoTrCache.en[str]) || enKey;
  }
  return (DATA_TERM_MAP[lang] && (DATA_TERM_MAP[lang][enKey] || DATA_TERM_MAP[lang][str])) || str;
}

function getAdaptiveTextNodes(root) {
  if (!root) return [];
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
      const parent = node.parentElement;
      if (!parent) return NodeFilter.FILTER_REJECT;
      if (parent.closest("script, style, select, option, .brand-title, .lang-select, .a11y-btn, [data-no-autotranslate]")) {
        return NodeFilter.FILTER_REJECT;
      }
      return NodeFilter.FILTER_ACCEPT;
    },
  });
  const nodes = [];
  let cur;
  while ((cur = walker.nextNode())) nodes.push(cur);
  return nodes;
}

function needsAdaptiveTranslation(raw, lang) {
  const text = String(raw || "").trim();
  if (!text || text.length < 2) return false;
  if (/^[\d\s.,:%+\-/$£€¥()·•×|@#]+$/.test(text)) return false;
  if (/^\d+\s*[×x]\s*\d+\s*px\b/i.test(text)) return false;
  if (/^(?:https?:\/\/|mailto:|tel:|\+?\d[\d\s\-()]{5,})/i.test(text)) return false;
  if (/^(?:GanMa\?!|Singpass|HealthHub|ScamShield)$/i.test(text)) return false;
  if (/English,\s*华语,\s*Melayu,\s*தமிழ்/i.test(text)) return false;
  if (/^[A-Za-z0-9_.\-]+\.(?:jpe?g|png|webp|gif|pdf)$/i.test(text)) return false;

  const hasCjk = /[\u4e00-\u9fff]/.test(text);
  const hasTa = /[\u0b80-\u0bff]/.test(text);
  const hasHi = /[\u0900-\u097f]/.test(text);
  if (lang === "en") {
    if (hasCjk || hasTa || hasHi) return true;
    return /\b(?:temujanji|janji\s+temu|poliklinik|klinik|tarikh|akaun|jumlah|bil|surat|semak|sila|bawa|anda|percuma|bantuan|perubatan|elektrik|bayaran|hospital|minggu|bulan|hari|esok|sampai|hingga|daripada|kepada)\b/i.test(text);
  }
  if (lang === "ms") {
    if (hasCjk || hasTa || hasHi) return true;
    if (/^(?:hospital|poliklinik|klinik|dental|bil|doktor)$/i.test(text)) return false;
    return /\b(?:the|a|an|my|your|his|her|our|their|you|this|that|these|those|for|with|from|and|or|but|if|to|of|in|on|at|by|is|are|was|were|be|been|will|would|should|can|must|go|buy|take|eat|drink|call|ask|see|visit|check|tap|click|read|bring|make|get|give|keep|pay|need|bill|electricity|water|gas|account|number|total|amount|due|date|appointment|clinic|hospital|polyclinic|doctor|dentist|medicine|blood|test|surgery|knee|heart|eye|grocery|groceries|market|park|notice|letter|summary|reminder|benefits|profile|health|help|hotline|contact|hello|uncle|aunt(?:y|ie)|last|next|soon|today|tomorrow|tonight|month|week|year|day|hour|minute|every|before|after|please|welcome|morning|afternoon|evening|night|upcoming|completed|active|age|gender|married|single|retired|male|female|confirm)\b/i.test(text)
      || /\b[a-z]{3,}(?:ing|tion|ment|ness|able|ible)\b/i.test(text);
  }
  const stripped = text
    .replace(/\b(?:NRIC|CHAS|CPF|CDC|OTP|SMS|PIN|GST|AXS|UEN|SP|DBS|OCBC|UOB|NHG|NUP|SGH|TTSH|NUH|CGH|KKH|AIC|SOS|HDB|MOH|PayNow|HealthHub|ScamShield|Singpass|TikTok|WhatsApp|AM|PM|PNG|JPEG|JPG|PDF|QR|px|gov\.sg)\b/gi, "")
    .replace(/\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/gi, "");
  if (/[A-Za-z]{2,}/.test(stripped)) return true;
  if (lang === "zh" && (hasTa || hasHi)) return true;
  if (lang === "ta" && (hasCjk || hasHi)) return true;
  return false;
}

function applyCachedAutoTranslationsToDom(root, lang) {
  const cache = appState.autoTrCache && appState.autoTrCache[lang];
  if (!root || !cache) return;
  for (const node of getAdaptiveTextNodes(root)) {
    const raw = node.nodeValue || "";
    const trimmed = raw.trim();
    const mapped = cache[trimmed];
    if (mapped && mapped !== trimmed) {
      const lead = raw.match(/^\s*/)[0];
      const trail = raw.match(/\s*$/)[0];
      node.nodeValue = `${lead}${mapped}${trail}`;
    }
  }
  root.querySelectorAll("[data-speak]").forEach((btn) => {
    const orig = (btn.getAttribute("data-speak") || "").trim();
    if (orig && cache[orig] && cache[orig] !== orig) {
      btn.setAttribute("data-speak", cache[orig]);
    }
  });
}

function scheduleAdaptivePageTranslate(lang, customRoot = null) {
  if (!customRoot && (appState.translatingLetter || appState.switchingLanguage)) return;
  // Showing an untranslated original on purpose: swapping single phrases would recreate mixed text.
  if (!customRoot && appState.route === "letter-result" && appState.letterTranslationFailed) return;
  const root = customRoot || document.getElementById("screenContainer");
  if (!root) return;
  const cache = appState.autoTrCache[lang] || (appState.autoTrCache[lang] = Object.create(null));
  const pending = [];
  const seen = new Set();

  for (const node of getAdaptiveTextNodes(root)) {
    const trimmed = (node.nodeValue || "").trim();
    if (!trimmed || seen.has(trimmed)) continue;
    seen.add(trimmed);
    if (cache[trimmed] || appState.autoTrAttempted[`${lang}|${trimmed}`]) continue;
    if (needsAdaptiveTranslation(trimmed, lang)) {
      pending.push(trimmed);
      if (pending.length >= 50) break;
    }
  }
  if (!pending.length) return;

  pending.forEach((txt) => {
    appState.autoTrAttempted[`${lang}|${txt}`] = true;
  });

  fetch("/api/translate-texts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ texts: pending, language: lang }),
  })
    .then(async (res) => {
      if (!res.ok) return;
      const data = await res.json();
      const map = (data && data.translations) || {};
      let updated = false;
      for (const [src, tr] of Object.entries(map)) {
        if (typeof tr === "string" && tr.trim() && tr.trim() !== src) {
          cache[src] = tr.trim();
          updated = true;
        }
      }
      if (updated && (appState.data.language || "en") === lang) {
        applyCachedAutoTranslationsToDom(root, lang);
        const mainRoot = document.getElementById("screenContainer");
        if (mainRoot && mainRoot !== root) applyCachedAutoTranslationsToDom(mainRoot, lang);
      }
    })
    .catch(() => {});
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function showToast(msg, durationMs = 2600) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => el.classList.add("hidden"), durationMs);
}

let speechSessionId = 0;
let speechQueueTimer = null;
let activeSpeakBtn = null;

function stopSpeech() {
  speechSessionId += 1;
  clearTimeout(speechQueueTimer);
  speechQueueTimer = null;
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  appState.speaking = false;
  activeSpeakBtn = null;
  document.querySelectorAll(".speaker-btn").forEach((b) => b.classList.remove("speaking"));
}

function pickSpeechVoice(targetLang) {
  if (!("speechSynthesis" in window) || typeof window.speechSynthesis.getVoices !== "function") return null;
  const voices = window.speechSynthesis.getVoices() || [];
  if (!voices.length) return null;
  const prefs = {
    en: ["en-sg", "en-gb", "en-au", "en-us", "en"],
    zh: ["zh-sg", "zh-cn", "zh-tw", "zh-hk", "zh"],
    ms: ["ms-my", "ms-sg", "id-id", "ms", "id"],
    ta: ["ta-in", "ta-sg", "ta-my", "ta"],
    hi: ["hi-in", "hi"],
  }[targetLang] || ["en-sg", "en-us", "en"];

  for (const pref of prefs) {
    const exactLocal = voices.find((v) => v.lang && v.lang.toLowerCase() === pref && v.localService);
    if (exactLocal) return exactLocal;
    const exact = voices.find((v) => v.lang && v.lang.toLowerCase() === pref);
    if (exact) return exact;
    const prefixMatch = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith(pref));
    if (prefixMatch) return prefixMatch;
  }
  return null;
}

function splitSpeechSegments(text) {
  const clean = String(text || "").replace(/\r\n/g, "\n").trim();
  if (!clean) return [];
  const blocks = clean.split(/\n+/).map((b) => b.trim()).filter(Boolean);
  const chunks = [];
  blocks.forEach((block, blockIdx) => {
    const sentences = block
      .split(/(?<=[.!?。！？।])\s+|(?<=[。！？।])/)
      .map((s) => s.trim())
      .filter(Boolean);
    const parts = sentences.length ? sentences : [block];
    parts.forEach((part, partIdx) => {
      if (part.length <= 160) {
        chunks.push({ text: part, pauseMs: partIdx === parts.length - 1 && blockIdx < blocks.length - 1 ? 360 : 180 });
      } else {
        const subParts = part.split(/(?<=[,;，；:：])\s*/).map((s) => s.trim()).filter(Boolean);
        let buf = "";
        subParts.forEach((sub, subIdx) => {
          const next = buf ? `${buf} ${sub}` : sub;
          if (next.length > 160 && buf) {
            chunks.push({ text: buf, pauseMs: 140 });
            buf = sub;
          } else {
            buf = next;
          }
          if (subIdx === subParts.length - 1 && buf) {
            chunks.push({
              text: buf,
              pauseMs: partIdx === parts.length - 1 && blockIdx < blocks.length - 1 ? 360 : 180,
            });
          }
        });
      }
    });
  });
  return chunks;
}

function speakText(text, btnEl, overrideLang = null) {
  if (!("speechSynthesis" in window)) {
    showToast(t("voice_unsupported"));
    return;
  }
  const cleanText = String(text || "").trim();
  if (!cleanText) return;
  if (appState.speaking && (!btnEl || btnEl === activeSpeakBtn)) {
    stopSpeech();
    return;
  }
  stopSpeech();

  const langMap = { en: "en-SG", zh: "zh-CN", ms: "ms-MY", ta: "ta-IN", hi: "hi-IN" };
  const resolvedBtn = btnEl && typeof btnEl === "object" && btnEl.classList ? btnEl : null;
  const targetLang = overrideLang || (resolvedBtn && resolvedBtn.getAttribute("data-speak-lang")) || appState.data.language || "en";
  const bcp47 = langMap[targetLang] || "en-SG";
  const voice = pickSpeechVoice(targetLang);
  const rate = targetLang === "zh" ? 0.90 : 0.94;
  const chunks = splitSpeechSegments(cleanText);
  if (!chunks.length) return;

  const sessionId = speechSessionId;
  appState.speaking = true;
  activeSpeakBtn = resolvedBtn;
  if (resolvedBtn) resolvedBtn.classList.add("speaking");

  let index = 0;
  const speakNext = () => {
    if (sessionId !== speechSessionId) return;
    if (index >= chunks.length) {
      stopSpeech();
      return;
    }
    const item = chunks[index];
    index += 1;
    const utter = new SpeechSynthesisUtterance(item.text);
    utter.lang = bcp47;
    if (voice) utter.voice = voice;
    utter.rate = rate;
    utter.pitch = 1.0;
    utter.onend = () => {
      if (sessionId !== speechSessionId) return;
      if (index >= chunks.length) {
        stopSpeech();
      } else {
        speechQueueTimer = setTimeout(speakNext, item.pauseMs);
      }
    };
    utter.onerror = () => {
      if (sessionId === speechSessionId) stopSpeech();
    };
    window.speechSynthesis.speak(utter);
  };
  speakNext();
}

function navigate(route, pushHistory = true) {
  stopSpeech();
  if (pushHistory && appState.route !== route) {
    appState.history.push(appState.route);
  }
  appState.route = route;
  render();
  document.getElementById("screenScroll").scrollTop = 0;
}

function goBack(fallback = "others") {
  stopSpeech();
  const prev = appState.history.pop();
  appState.route = prev || fallback;
  render();
  document.getElementById("screenScroll").scrollTop = 0;
}

function updateBottomNav() {
  const bottomNav = document.querySelector(".bottom-nav");
  const navTodos = document.getElementById("navTodos");
  const navMic = document.getElementById("navMic");
  const navOthers = document.getElementById("navOthers");

  if (appState.route === "login") {
    bottomNav.classList.add("hidden");
    return;
  }
  bottomNav.classList.remove("hidden");

  navTodos.classList.remove("active");
  navMic.classList.remove("active");
  navOthers.classList.remove("active");

  if (appState.route === "todos") {
    navTodos.classList.add("active");
  } else if (appState.route === "home") {
    navMic.classList.add("active");
  } else {
    navOthers.classList.add("active");
  }

  navMic.classList.toggle("voice-listening", appState.voiceAssistant.state === "listening");
  navMic.classList.toggle("voice-processing", appState.voiceAssistant.state === "processing");
  navMic.setAttribute("aria-pressed", String(appState.voiceAssistant.active));
  navMic.setAttribute("aria-busy", String(appState.voiceAssistant.state === "processing"));
  const voiceSheet = document.getElementById("modalContent");
  if (voiceSheet) {
    voiceSheet.classList.toggle("voice-listening", appState.voiceAssistant.state === "listening");
    voiceSheet.classList.toggle("voice-processing", appState.voiceAssistant.state === "processing");
  }
  navMic.setAttribute("aria-label", t("nav_mic"));
  navTodos.querySelector(".nav-label").textContent = t("nav_todos");
  navMic.querySelector(".nav-label").textContent = t("nav_mic");
  navOthers.querySelector(".nav-label").textContent = t("nav_others");
  document.getElementById("dismissMicGestureHint")?.setAttribute("aria-label", t("dismiss_mic_hint"));
  updateMicGestureHint();
}

const MIC_GESTURE_HINT_KEY = "ganma-mic-gesture-hint-dismissed";
let micGestureHintInitialized = false;
let micGestureHintDismissed = false;

function updateMicGestureHint() {
  const hint = document.getElementById("micGestureHint");
  const label = document.getElementById("micGestureHintText");
  if (!hint || !label) return;
  if (!micGestureHintInitialized) {
    micGestureHintInitialized = true;
    try {
      micGestureHintDismissed = localStorage.getItem(MIC_GESTURE_HINT_KEY) === "true";
    } catch (error) {
      console.error("Could not read the microphone hint preference.", error);
    }
  }
  label.textContent = t("mic_gesture_hint");
  const visible = !micGestureHintDismissed && appState.route !== "login";
  hint.classList.toggle("hidden", !visible);
  const navMic = document.getElementById("navMic");
  if (visible) navMic?.setAttribute("aria-describedby", "micGestureHintText");
  else navMic?.removeAttribute("aria-describedby");
}

function dismissMicGestureHint() {
  micGestureHintDismissed = true;
  try {
    localStorage.setItem(MIC_GESTURE_HINT_KEY, "true");
  } catch (error) {
    console.error("Could not save the microphone hint preference.", error);
  }
  updateMicGestureHint();
}

function speakerIconSvg() {
  return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path><path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path></svg>`;
}

function micIconSvg(size = 22) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2" width="6" height="11" rx="3"></rect><path d="M5 10v1a7 7 0 0 0 14 0v-1"></path><line x1="12" y1="18" x2="12" y2="22"></line><line x1="8" y1="22" x2="16" y2="22"></line></svg>`;
}

function bellIconSvg(size = 20) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"></path><path d="M10 21h4"></path></svg>`;
}

function calendarIconSvg(size = 20) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"></rect><path d="M16 2v4M8 2v4M3 10h18"></path></svg>`;
}

function clockIconSvg(size = 20) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M12 6v6l4 2"></path></svg>`;
}

function chevronRightIconSvg(size = 18) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"></path></svg>`;
}

function trashIconSvg(size = 18) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"></path><path d="M10 11v6"></path><path d="M14 11v6"></path><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"></path></svg>`;
}

function homePillHtml() {
  return `<button class="home-pill" type="button" data-nav="home">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5L12 3l9 7.5"></path><path d="M5 9.5V21h14V9.5"></path></svg>
    ${escapeHtml(t("home"))}
  </button>`;
}

function textSizeSettingsButtonHtml() {
  const expanded = textSizeSettingsTrigger ? "true" : "false";
  return `<button class="text-size-toggle" id="textSizeSettingsBtn" type="button" aria-label="${escapeHtml(t("text_size"))}" aria-haspopup="dialog" aria-controls="modalBackdrop" aria-expanded="${expanded}">Aa</button>`;
}

function renderTextSizeSettingsPanel() {
  const options = [
    { value: "normal", label: "text_size_normal", percentage: "100%" },
    { value: "large", label: "text_size_large", percentage: "115%" },
    { value: "extraLarge", label: "text_size_extra_large", percentage: "130%" },
  ];

  return `
    <section class="text-size-settings">
      <h2 id="textSizeSettingsTitle" class="text-size-panel-title">${escapeHtml(t("text_size"))}</h2>
      <p id="textSizeSettingsDescription" class="text-size-panel-description">${escapeHtml(t("text_size_description"))}</p>
      <fieldset class="text-size-options">
        <legend>${escapeHtml(t("text_size"))}</legend>
        ${options.map((option) => `
          <label class="text-size-option${appState.textSize === option.value ? " selected" : ""}">
            <input type="radio" name="appTextSize" value="${option.value}" ${appState.textSize === option.value ? "checked" : ""} />
            <span class="text-size-option-copy">
              <span class="text-size-option-label">${escapeHtml(t(option.label))}</span>
              <span class="text-size-option-scale">${option.percentage}</span>
            </span>
          </label>
        `).join("")}
      </fieldset>
      <div class="text-size-preview">
        <span class="text-size-preview-label">${escapeHtml(t("text_size_preview"))}</span>
        <p class="text-size-preview-copy" aria-live="polite">${escapeHtml(t("text_size_preview_copy"))}</p>
      </div>
      <button class="btn-primary text-size-done" type="button" id="closeTextSizeSettingsBtn">${escapeHtml(t("text_size_done"))}</button>
    </section>
  `;
}

function brandBadgeSvg(size = 34) {
  return `
  <svg width="${size}" height="${size}" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M32 6C17.6 6 6 17 6 30.6c0 7 3.1 13.3 8.1 17.7l-3.1 7.6 8.3-3.1c3.8 1.7 8 2.6 12.7 2.6 14.4 0 26-11 26-24.8S46.4 6 32 6z" fill="#D83879"/>
    <ellipse cx="32" cy="21.5" rx="4.4" ry="5.8" fill="#FFFFFF"/>
    <ellipse cx="32" cy="39.5" rx="4.4" ry="5.8" fill="#FFFFFF"/>
    <ellipse cx="23" cy="30.5" rx="5.8" ry="4.4" fill="#FFFFFF"/>
    <ellipse cx="41" cy="30.5" rx="5.8" ry="4.4" fill="#FFFFFF"/>
    <circle cx="32" cy="30.5" r="3.2" fill="#F7C873"/>
  </svg>`;
}

function brandLogoHtml() {
  return `
    <div class="brand-logo">
      <span class="brand-flower-badge">${brandBadgeSvg(34)}</span>
      <span class="brand-wordmark">ganma<span class="brand-punct">?!</span></span>
    </div>`;
}

function petalHaloSvg() {
  return `
  <svg class="petal-halo-svg" viewBox="0 0 210 210" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <g fill="#F6D5E3">
      <ellipse cx="105" cy="24" rx="22" ry="26"/>
      <ellipse cx="105" cy="186" rx="22" ry="26"/>
      <ellipse cx="24" cy="105" rx="26" ry="22"/>
      <ellipse cx="186" cy="105" rx="26" ry="22"/>
      <ellipse cx="48" cy="48" rx="22" ry="24" transform="rotate(-45 48 48)"/>
      <ellipse cx="162" cy="48" rx="22" ry="24" transform="rotate(45 162 48)"/>
      <ellipse cx="48" cy="162" rx="22" ry="24" transform="rotate(45 48 162)"/>
      <ellipse cx="162" cy="162" rx="22" ry="24" transform="rotate(-45 162 162)"/>
    </g>
  </svg>`;
}

function formattedTodayLabel() {
  const langMap = { en: "en-SG", zh: "zh-SG", ms: "ms-MY", ta: "ta-IN" };
  const locale = langMap[appState.data.language || "en"] || "en-SG";
  try {
    return new Date().toLocaleDateString(locale, { weekday: "long", day: "numeric", month: "long" });
  } catch (_) {
    return "";
  }
}

function formatReminderDateTime(value) {
  const raw = trData(value || t("soon"));
  const language = appState.data.language || "en";
  const locale = { en: "en-SG", zh: "zh-SG", ms: "ms-MY", ta: "ta-IN" }[language] || "en-SG";
  const dateMatch =
    raw.match(/\b(\d{4})-(\d{1,2})-(\d{1,2})\b/) ||
    raw.match(/(\d{4})年(\d{1,2})月(\d{1,2})日/) ||
    raw.match(/\b(\d{1,2})\/(\d{1,2})\/(\d{4})\b/);
  const dayFirstMatch = raw.match(/\b(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})\b/);
  const monthFirstMatch = raw.match(/\b([A-Za-z]+)\s+(\d{1,2}),?\s+(\d{4})\b/);
  const monthNumbers = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
  let year;
  let month;
  let day;

  if (dateMatch) {
    if (dateMatch[0].includes("-")) {
      [, year, month, day] = dateMatch;
    } else if (dateMatch[0].includes("年")) {
      [, year, month, day] = dateMatch;
    } else {
      [, day, month, year] = dateMatch;
    }
  } else if (dayFirstMatch) {
    [, day, month, year] = dayFirstMatch;
    month = monthNumbers[month.slice(0, 3).toLowerCase()];
  } else if (monthFirstMatch) {
    [, month, day, year] = monthFirstMatch;
    month = monthNumbers[month.slice(0, 3).toLowerCase()];
  }

  const date = year && month && day ? new Date(Date.UTC(Number(year), Number(month) - 1, Number(day))) : null;
  const validDate = date && date.getUTCFullYear() === Number(year) && date.getUTCMonth() === Number(month) - 1 && date.getUTCDate() === Number(day);
  const timeMatch = raw.match(/\b(\d{1,2}):(\d{2})\s*(AM|PM)?\b/i);
  let dateText = raw;
  let timeText = t("time_to_confirm");

  if (validDate) {
    dateText = new Intl.DateTimeFormat(locale, {
      weekday: "long",
      day: "numeric",
      month: "long",
      year: "numeric",
      timeZone: "UTC",
    }).format(date);
  } else if (timeMatch) {
    dateText = raw.replace(timeMatch[0], "").replace(/[\s,·-]+$/, "").trim() || t("soon");
  }

  if (timeMatch) {
    let hours = Number(timeMatch[1]);
    const minutes = Number(timeMatch[2]);
    const meridiem = (timeMatch[3] || "").toUpperCase();
    if (meridiem === "PM" && hours < 12) hours += 12;
    if (meridiem === "AM" && hours === 12) hours = 0;
    if (hours < 24 && minutes < 60) {
      timeText = new Intl.DateTimeFormat(locale, {
        hour: "numeric",
        minute: "2-digit",
        timeZone: "UTC",
      }).format(new Date(Date.UTC(2026, 0, 1, hours, minutes)));
    }
  }

  return { date: dateText, time: timeText };
}

/* ---------- Screen Renderers ---------- */

function renderLangSelect(compact = false) {
  const { language } = appState.data;
  return `
      <div class="lang-select-wrap${compact ? " compact" : ""}">
        <span class="lang-globe" aria-hidden="true">
          <svg width="${compact ? 14 : 16}" height="${compact ? 14 : 16}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>
        </span>
        <select class="lang-select" id="langSelect" aria-label="${escapeHtml(t("choose_language"))}">
          <option value="en" ${language === "en" ? "selected" : ""}>English</option>
          <option value="zh" ${language === "zh" ? "selected" : ""}>华语</option>
          <option value="ms" ${language === "ms" ? "selected" : ""}>Melayu</option>
          <option value="ta" ${language === "ta" ? "selected" : ""}>தமிழ்</option>
        </select>
        <span class="lang-chevron" aria-hidden="true">▾</span>
      </div>`;
}

function renderSubHeader({ backRoute = null, navRoute = null, labelKey = "back", showHome = true } = {}) {
  const backBtn = navRoute
    ? `<button class="back-link" type="button" data-nav="${escapeHtml(navRoute)}">‹ ${escapeHtml(t(labelKey))}</button>`
    : `<button class="back-link" type="button" data-back="${escapeHtml(backRoute || "others")}">‹ ${escapeHtml(t(labelKey))}</button>`;
  return `
    <div class="sub-header">
      ${backBtn}
      <div class="sub-header-actions">
        ${showHome ? homePillHtml() : ""}
        ${renderLangSelect(true)}
        ${textSizeSettingsButtonHtml()}
      </div>
    </div>`;
}

function renderBrandBar(centeredLogo = false) {
  if (centeredLogo) {
    return `
      <div class="brand-bar login-brand-bar">
        ${brandLogoHtml()}
        <div class="top-controls">
          ${renderLangSelect(true)}
          ${textSizeSettingsButtonHtml()}
        </div>
      </div>
    `;
  }
  return `
    <div class="brand-bar">
      ${brandLogoHtml()}
      <div class="top-controls">
        ${renderLangSelect(true)}
        ${textSizeSettingsButtonHtml()}
      </div>
    </div>
  `;
}

function renderLogin() {
  const spoken = t("login_spoken");
  return `
    <div class="login-shell">
      ${renderBrandBar(true)}
      <div class="login-hero">
        <div class="shophouse-wrap">
          <img class="shophouse-image" src="/static/assets/illustrations/peranakan-shophouse.png" alt="Watercolor illustration of pastel Peranakan shophouses surrounded by flowers" />
        </div>

        <div class="login-heading-row">
          <h1 class="page-title login-title">${escapeHtml(t("login_singpass"))}</h1>
          <button class="speaker-btn login-speaker-btn" type="button" data-speak="${escapeHtml(spoken)}" aria-label="${escapeHtml(t("read_to_me"))}">
            ${speakerIconSvg()}
          </button>
        </div>
        <p class="page-subtitle login-description">
          ${escapeHtml(t("login_myinfo_note"))}
        </p>

        <button class="btn-singpass" type="button" id="openSingpassBtn">
          <span class="singpass-badge">singpass</span>
          <span>${escapeHtml(t("login_singpass"))}</span>
        </button>

        <div class="privacy-note-card">
          <span class="privacy-note-icon" aria-hidden="true">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
          </span>
          <span>${escapeHtml(t("privacy_note"))}</span>
        </div>
      </div>
    </div>
  `;
}

function renderHome() {
  const { profile, todos } = appState.data;
  const greetingName = trData(profile.greeting_name || "Uncle Teo");
  const remindedActive = (todos || []).filter((x) => !x.done && x.reminded);
  const nextActive = remindedActive[0] || (todos || []).find((x) => !x.done);
  const reminderDateTime = nextActive ? formatReminderDateTime(nextActive.due_date) : null;
  const spoken = `${t("greeting_prefix")}, ${greetingName}! ${t("home_sub")}`;

  return `
    ${renderBrandBar()}

    <div class="date-eyebrow">${escapeHtml(formattedTodayLabel())}</div>
    <div class="title-row">
      <h1 class="page-title">${escapeHtml(t("greeting_prefix"))}, ${escapeHtml(greetingName)}!</h1>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(spoken)}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>

    ${
      nextActive
        ? `<button class="reminder-pill-card" type="button" data-nav="todos">
             <span class="reminder-card-content">
               <span class="reminder-card-heading"><span class="reminder-card-meta-icon" aria-hidden="true">${bellIconSvg()}</span><span>${escapeHtml(t("next_reminder_heading"))}</span></span>
               <span class="reminder-card-title">${escapeHtml(trData(nextActive.title))}</span>
               <span class="reminder-card-meta">
                 <span class="reminder-card-meta-row"><span class="reminder-card-meta-icon" aria-hidden="true">${calendarIconSvg()}</span><span class="reminder-card-meta-text">${escapeHtml(reminderDateTime.date)}</span></span>
                 <span class="reminder-card-meta-row"><span class="reminder-card-meta-icon" aria-hidden="true">${clockIconSvg()}</span><span class="reminder-card-meta-text">${escapeHtml(reminderDateTime.time)}</span></span>
               </span>
             </span>
             <span class="reminder-card-chevron" aria-hidden="true">${chevronRightIconSvg()}</span>
           </button>`
        : `<p class="page-subtitle">${escapeHtml(t("home_sub"))}</p>`
    }

    <div class="home-hero-section">
      <button class="petal-mic-wrap" type="button" id="tapSpeakBtn" aria-label="${escapeHtml(t("tap_to_speak"))}">
        ${petalHaloSvg()}
        <span class="petal-badge-mini">${brandBadgeSvg(36)}</span>
        <span class="petal-mic-btn" aria-hidden="true">${micIconSvg(68)}</span>
      </button>
      <h2 class="tap-talk-title">${escapeHtml(t("tap_to_speak"))}</h2>
      <p class="hero-caption">${escapeHtml(t("voice_hint_examples"))}</p>
      <div class="home-quick-actions">
        <button class="home-quick-btn home-quick-scan" type="button" data-nav="scan">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" aria-hidden="true"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>
          <span>${escapeHtml(t("scan_letter"))}</span>
        </button>
        <button class="home-quick-btn home-quick-help" type="button" data-nav="hotlines">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
          <span>${escapeHtml(t("talk_person"))}</span>
        </button>
      </div>
    </div>
  `;
}

function renderTodos() {
  const todos = appState.data.todos || [];
  const active = todos.filter((x) => !x.done);
  const done = todos.filter((x) => x.done);
  const filter = appState.todoFilter || "all";

  const showActive = filter === "all" || filter === "upcoming";
  const showDone = filter === "all" || filter === "done";

  const spokenSummary =
    active.length > 0
      ? `${t("todo_spoken_prefix")} ${active.map((a) => `${trData(a.title)}, ${trData(a.due_date || "Soon")}, ${trData(a.where || "Polyclinic")}`).join(". ")}.`
      : t("todo_empty_spoken");

  return `
    ${renderSubHeader({ navRoute: "home", labelKey: "home", showHome: false })}
    <div class="title-row">
      <h1 class="page-title">${escapeHtml(t("todo_title"))}</h1>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(spokenSummary)}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>

    <div class="todo-filter-strip">
      <button class="filter-pill ${filter === "all" ? "active" : ""}" type="button" data-todo-filter="all">${escapeHtml(t("todo_filter_all"))} (${todos.length})</button>
      <button class="filter-pill ${filter === "upcoming" ? "active" : ""}" type="button" data-todo-filter="upcoming">${escapeHtml(t("todo_filter_upcoming"))} (${active.length})</button>
      <button class="filter-pill ${filter === "done" ? "active" : ""}" type="button" data-todo-filter="done">${escapeHtml(t("todo_filter_done"))} (${done.length})</button>
    </div>

    ${
      showActive
        ? `
    <div class="section-label">${escapeHtml(t("coming_next"))}</div>
    ${
      active.length
        ? active
            .map(
              (item) => `
      <div class="card ${item.reminded ? "card-pink-tint" : ""}">
        <div class="card-header-flex" style="justify-content:space-between;">
          <div style="display:flex;gap:12px;align-items:flex-start;min-width:0;flex:1;">
            <button class="todo-check-box" type="button" data-done-id="${escapeHtml(item.id)}" aria-label="${escapeHtml(t("mark_done"))}"></button>
            <div class="todo-title-wrap">
              <h2 class="card-title">${escapeHtml(trData(item.title))}</h2>
              <p class="card-sub" style="${item.reminded ? "color:var(--pink-dark);font-weight:700;" : ""}">${escapeHtml(trData(item.frequency || "One-time"))}${item.reminded && item.remind_at ? ` · 🔔 ${escapeHtml(trData(item.remind_at))}` : ""}</p>
            </div>
          </div>
          <div class="todo-card-actions">
            <button class="speaker-btn" style="width:38px;height:38px;" type="button" data-speak="${escapeHtml(`${trData(item.title)}. ${trData(item.due_date || "Soon")}, ${trData(item.where || "Polyclinic")}`)}" aria-label="${escapeHtml(t("read_to_me"))}">
              ${speakerIconSvg()}
            </button>
            <button class="todo-delete-btn" type="button" data-delete-todo-id="${escapeHtml(item.id)}" aria-label="${escapeHtml(t("delete_todo"))}" title="${escapeHtml(t("delete_todo"))}">
              ${trashIconSvg(17)}
            </button>
          </div>
        </div>
        ${
          item.tags && item.tags.length
            ? `<div class="pill-row">${item.tags.map((tag) => `<span class="pill-tag">${escapeHtml(trData(tag))}</span>`).join("")}</div>`
            : ""
        }
        <div class="meta-grid-2">
          <div>
            <div class="meta-label">${escapeHtml(t("next_due"))}</div>
            <div class="meta-val">${escapeHtml(trData(item.due_date || "Soon"))}</div>
          </div>
          <div>
            <div class="meta-label">${escapeHtml(t("where_label"))}</div>
            <div class="meta-val">${escapeHtml(trData(item.where || "Polyclinic"))}</div>
          </div>
        </div>
        <div class="btn-row-2">
          <button class="btn-sm-outline ${item.reminded ? "active" : ""}" type="button" data-remind-id="${escapeHtml(item.id)}">
            ${escapeHtml(item.reminded ? t("reminded") : t("remind_me"))}
          </button>
          <button class="btn-sm-solid" type="button" data-done-id="${escapeHtml(item.id)}">
            ${escapeHtml(t("mark_done"))}
          </button>
        </div>
      </div>`
            )
            .join("")
        : `<div class="card"><p class="card-sub" style="margin:0;">${escapeHtml(t("all_caught_up"))}</p></div>`
    }`
        : ""
    }

    ${
      showDone && done.length
        ? `
    <div class="section-label">${escapeHtml(t("already_done"))}</div>
    ${done
      .map(
        (item) => `
      <div class="card done-card">
        <div class="done-left">
          <span class="check-circle" aria-hidden="true">✓</span>
          <div>
            <div style="font-weight:800;font-size:1.0625rem;">${escapeHtml(trData(item.title))}</div>
            <div class="card-sub">${escapeHtml(t("last_done"))} ${escapeHtml(trData(item.last_done || "Recently"))}</div>
          </div>
        </div>
        <div class="todo-card-actions">
          <button class="back-link" style="font-size:0.875rem;color:var(--pink);" type="button" data-done-id="${escapeHtml(item.id)}">${escapeHtml(t("undo"))}</button>
          <button class="todo-delete-btn" type="button" data-delete-todo-id="${escapeHtml(item.id)}" aria-label="${escapeHtml(t("delete_todo"))}" title="${escapeHtml(t("delete_todo"))}">
            ${trashIconSvg(16)}
          </button>
        </div>
      </div>`
      )
      .join("")}`
        : ""
    }

    <div class="todo-fab-row">
      <button class="btn-pink-pill" type="button" id="addTodoBtn">
        <span>${escapeHtml(t("add_a_task"))}</span>
      </button>
    </div>
  `;
}

function benefitsSummary() {
  return (appState.data.evaluated_benefits || {}).summary || {};
}

function renderOthers() {
  const { profile, todos } = appState.data;
  const activeCount = (todos || []).filter((x) => !x.done).length;
  const spoken = t("others_spoken", { name: profile.name });
  return `
    ${renderSubHeader({ navRoute: "home", labelKey: "home", showHome: false })}
    <div class="title-row">
      <h1 class="page-title">${escapeHtml(t("others_title"))}</h1>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(spoken)}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>
    <div style="height:12px;"></div>

    <button class="menu-card" type="button" data-nav="scan">
      <span class="menu-card-icon" aria-hidden="true">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7V5a2 2 0 0 1 2-2h2"/><path d="M16 3h2a2 2 0 0 1 2 2v2"/><path d="M20 17v2a2 2 0 0 1-2 2h-2"/><path d="M8 21H6a2 2 0 0 1-2-2v-2"/><line x1="8" y1="9" x2="16" y2="9"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>
      </span>
      <span class="menu-card-body">
        <div class="menu-card-title">${escapeHtml(t("scan_letter"))}</div>
        <div class="menu-card-sub">${escapeHtml(t("scan_letter_sub"))}</div>
      </span>
      <span class="chevron-right">›</span>
    </button>

    <button class="menu-card" type="button" data-nav="todos">
      <span class="menu-card-icon" aria-hidden="true">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 7 5 9 8 5"></polyline><line x1="11" y1="7" x2="21" y2="7"></line><polyline points="3 14 5 16 8 12"></polyline><line x1="11" y1="14" x2="21" y2="14"></line><line x1="3" y1="20" x2="21" y2="20"></line></svg>
      </span>
      <span class="menu-card-body">
        <div class="menu-card-title">${escapeHtml(t("todo_title"))}</div>
        <div class="menu-card-sub">${escapeHtml(t("others_todo_sub", { count: activeCount }))}</div>
      </span>
      <span class="chevron-right">›</span>
    </button>

    <button class="menu-card" type="button" data-nav="benefits">
      <span class="menu-card-icon" aria-hidden="true">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="6" width="20" height="14" rx="3"/><path d="M16 13h4"/><path d="M2 10h20"/></svg>
      </span>
      <span class="menu-card-body">
        <div class="menu-card-title">${escapeHtml(t("my_benefits"))}</div>
        <div class="menu-card-sub">${escapeHtml((() => {
          const n = benefitsSummary().action_count;
          if (!n) return t("others_benefits_sub");
          return n === 1 ? t("others_benefits_todo_one") : t("others_benefits_todo", { count: n });
        })())}</div>
      </span>
      <span class="chevron-right">›</span>
    </button>

    <button class="menu-card" type="button" data-nav="profile">
      <span class="menu-card-icon" aria-hidden="true">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 4-6 8-6s8 2 8 6"/></svg>
      </span>
      <span class="menu-card-body">
        <div class="menu-card-title">${escapeHtml(t("my_profile"))}</div>
        <div class="menu-card-sub">${escapeHtml(profile.name)} · ${escapeHtml(t("singpass_synced"))}</div>
      </span>
      <span class="chevron-right">›</span>
    </button>

    <div style="height:18px;"></div>
    <button class="btn-secondary" type="button" data-nav="hotlines">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.362 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.338 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
      <span>${escapeHtml(t("talk_person"))}</span>
    </button>

    ${
      appState.deferredInstallPrompt
        ? `<div class="install-pwa-bar">
             <div style="font-weight:700;font-size:0.9375rem;">${escapeHtml(t("install_add_home"))}</div>
             <button class="btn-sm-solid" style="flex:0 0 auto;padding:9px 14px;" type="button" id="installPwaBtn">${escapeHtml(t("install_app"))}</button>
           </div>`
        : ""
    }
  `;
}

function benefitItems() {
  const cats = (appState.data.evaluated_benefits && appState.data.evaluated_benefits.categories) || {};
  return [...(cats.govbenefits || []), ...(cats.medihealth || []), ...(cats.chas || [])];
}

function benefitTodoExists(b) {
  if (!b || !b.suggested_todo) return false;
  const titles = [b.suggested_todo.title, b.suggested_todo.en_title].filter(Boolean);
  return (appState.data.todos || []).some((x) => !x.done && (titles.includes(x.title) || titles.includes(trData(x.title))));
}

function renderBenefits() {
  const evaluated = appState.data.evaluated_benefits || { summary: {}, categories: {}, ranked: [] };
  const summary = evaluated.summary || {};
  const allRanked = (evaluated.ranked || []).filter((b) => b.eligible);
  const tab = appState.benefitTab || "all";
  const ranked = tab === "all" ? allRanked : allRanked.filter((b) => b.category === tab);
  const actions = ranked.filter((b) => b.kind === "action");
  const cards = ranked.filter((b) => b.kind === "card");
  const autos = ranked.filter((b) => b.kind === "auto");
  const autoOpen = Boolean(appState.benefitsAutoOpen) || tab !== "all";
  const cashNames = { "cpf-life": t("cash_cpf"), "cdc-vouchers": t("cash_cdc"), "gst-voucher": t("cash_gstv"), "ap-seniors-bonus": t("cash_bonus") };
  const breakdown = (summary.cash_parts || []).map((p) => `${cashNames[p.id] || p.id} ${p.amount}`).join(" + ");
  const totalText = t("benefits_total_cash", { amount: summary.yearly_cash_label || "" });
  const nextAuto = autos.find((b) => b.id === "cpf-life") || autos[0];

  const spoken = [
    t("my_benefits"),
    `${t("benefits_total_lead")} ${totalText}.`,
    `${t("benefits_todo_heading", { count: actions.length })}: ${actions.map((b) => b.title).join(", ")}.`,
    `${t("benefits_cards_heading")}: ${cards.map((b) => b.title).join(", ")}.`,
    `${t("benefits_auto_heading")}: ${autos.map((b) => b.title).join(", ")}.`,
  ].join(" ");

  const actionCard = (b) => {
    const inTodo = benefitTodoExists(b);
    return `
      <div class="card benefit-action-card">
        <div class="benefit-card-head">
          <h2 class="card-title">${escapeHtml(b.title)}</h2>
          ${b.date_value ? `<span class="benefit-tag">${escapeHtml(b.date_value)}</span>` : ""}
        </div>
        <p class="card-sub">${escapeHtml(b.subtitle || "")}</p>
        <p class="benefit-amount">${escapeHtml(b.amount || "")}</p>
        <div class="btn-row-2">
          <button class="btn-sm-solid" type="button" data-claim-benefit="${escapeHtml(b.id)}">${escapeHtml(t("show_me_how"))}</button>
          ${
            inTodo
              ? `<button class="btn-sm-outline active" type="button" data-nav="todos">${escapeHtml(t("benefits_in_todo"))}</button>`
              : `<button class="btn-sm-outline" type="button" data-benefit-remind="${escapeHtml(b.id)}">${escapeHtml(t("remind_me"))}</button>`
          }
        </div>
      </div>`;
  };

  return `
    ${renderSubHeader({ backRoute: "others", labelKey: "back", showHome: true })}
    <div class="title-row">
      <h1 class="page-title">${escapeHtml(t("my_benefits"))}</h1>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(spoken)}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>
    <p class="benefits-checked-line"><span aria-hidden="true">✓</span> ${escapeHtml(t("benefits_checked_line", { count: summary.eligible_count || allRanked.length }))}</p>

    <div class="benefits-total-card">
      <div class="benefits-total-lead">${escapeHtml(t("benefits_total_lead"))}</div>
      <div class="benefits-total-amount">${escapeHtml(totalText)}</div>
      ${breakdown ? `<div class="benefits-total-breakdown">${escapeHtml(breakdown)}</div>` : ""}
      <div class="benefits-total-extra">${escapeHtml(t("benefits_total_extra"))}</div>
    </div>

    <div class="tab-strip benefits-tabs" role="group" style="grid-template-columns:repeat(4, 1fr);">
      ${["all", "govbenefits", "medihealth", "chas"]
        .map((k) => `<button class="tab-pill ${tab === k ? "active" : ""}" type="button" data-benefit-tab="${k}" aria-pressed="${tab === k ? "true" : "false"}">${escapeHtml(t("tab_" + k))}</button>`)
        .join("")}
    </div>

    ${
      actions.length || tab === "all"
        ? `<div class="section-heading benefits-todo-heading">${escapeHtml(t("benefits_todo_heading", { count: actions.length }))}</div>
    ${actions.length ? actions.map(actionCard).join("") : `<div class="card"><p class="card-sub" style="margin:0;">${escapeHtml(t("benefits_todo_none"))}</p></div>`}`
        : ""
    }

    ${
      cards.length
        ? `<div class="section-heading">${escapeHtml(t("benefits_cards_heading"))}</div>
           ${cards
             .map(
               (b) => `
             <button class="menu-card benefit-card-row" type="button" data-benefit-card="${escapeHtml(b.id)}">
               <span class="menu-card-icon" style="width:46px;height:46px;" aria-hidden="true">
                 <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h4"/></svg>
               </span>
               <span class="menu-card-body">
                 <div class="menu-card-title" style="font-size:1.125rem;">${escapeHtml(b.title)}</div>
                 <div class="menu-card-sub">${escapeHtml(b.amount || b.subtitle || "")}</div>
               </span>
               <span class="chevron-right">›</span>
             </button>`
             )
             .join("")}`
        : ""
    }

    ${
      autos.length
        ? `<div class="section-heading">${escapeHtml(t("benefits_auto_heading"))}</div>
           <button class="card benefits-auto-toggle" type="button" id="benefitsAutoToggle" aria-expanded="${autoOpen ? "true" : "false"}">
             <span class="benefits-auto-names">✓ ${escapeHtml(autos.map((b) => b.title).join(", "))}</span>
             ${nextAuto ? `<span class="card-sub">${escapeHtml(t("benefits_auto_next", { title: nextAuto.title, when: nextAuto.date_value || "" }))}</span>` : ""}
             <span class="benefits-auto-hint">${escapeHtml(autoOpen ? t("benefits_auto_hide") : t("benefits_auto_show", { count: autos.length }))}</span>
           </button>
           ${
             autoOpen
               ? autos
                   .map(
                     (b) => `
             <div class="card benefit-auto-row">
               <div class="benefit-card-head">
                 <strong>${escapeHtml(b.title)}</strong>
               </div>
               <div class="benefit-amount">${escapeHtml(b.amount || "")}</div>
               <div class="card-sub">${escapeHtml(b.date_label || "")} ${escapeHtml(b.date_value || "")}${b.auto_note ? ` · ${escapeHtml(b.auto_note)}` : ""}</div>
               ${(b.how_to_claim && b.how_to_claim.length) || b.link ? `<button class="btn-sm-outline" style="margin-top:10px;" type="button" data-claim-benefit="${escapeHtml(b.id)}">${escapeHtml(t("how_to_claim"))} ›</button>` : ""}
             </div>`
                   )
                   .join("")
               : ""
           }`
        : ""
    }

    <div class="section-heading">${escapeHtml(t("need_help"))}</div>
    <button class="menu-card" type="button" data-nav="hotlines">
      <span class="menu-card-icon" style="width:46px;height:46px;" aria-hidden="true">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.362 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.338 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
      </span>
      <span class="menu-card-body">
        <div class="menu-card-title" style="font-size:1.125rem;">${escapeHtml(t("hotlines_title"))}</div>
        <div class="menu-card-sub">${escapeHtml(t("hotlines_sub"))}</div>
      </span>
      <span class="chevron-right">›</span>
    </button>

    <button class="btn-blush" type="button" data-quick-ask="${escapeHtml(t("chip_rank_query"))}">
      ${micIconSvg(20)}
      <span>${escapeHtml(t("ask_benefits"))}</span>
    </button>
    <button class="text-action-center" type="button" data-nav="profile">${escapeHtml(t("update_details"))}</button>
  `;
}

function renderProfile() {
  const { profile, auth } = appState.data;
  const spoken = `${t("my_profile")}. ${profile.name}, ${trData(profile.tier)}, ${trData(profile.gender)}, ${t("age")} ${profile.age}, ${trData(profile.marital_status)}, ${trData(profile.occupation)}, ${trData(profile.home)}. ${t("my_health")}: ${(profile.health || []).map(trData).join(", ")}.`;

  return `
    ${renderSubHeader({ backRoute: "others", labelKey: "back", showHome: true })}

    <div class="profile-header">
      <div class="avatar-circle">${escapeHtml(profile.initials || "TE")}</div>
      <div style="flex:1;">
        <h1 class="page-title" style="font-size:1.6875rem;">${escapeHtml(profile.name)}</h1>
        <div class="card-sub" style="font-size:1rem;">${escapeHtml(trData(profile.tier))} · Singpass ${escapeHtml((auth && auth.nric_masked) || t("verified"))}</div>
      </div>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(spoken)}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>

    <div class="card">
      <div class="info-table">
        <div class="info-row"><span class="info-row-label">${escapeHtml(t("gender"))}</span><span class="info-row-val">${escapeHtml(trData(profile.gender))}</span></div>
        <div class="info-row"><span class="info-row-label">${escapeHtml(t("age"))}</span><span class="info-row-val">${escapeHtml(profile.age)}</span></div>
        <div class="info-row"><span class="info-row-label">${escapeHtml(t("marital_status"))}</span><span class="info-row-val">${escapeHtml(trData(profile.marital_status))}</span></div>
        <div class="info-row"><span class="info-row-label">${escapeHtml(t("occupation"))}</span><span class="info-row-val">${escapeHtml(trData(profile.occupation))}</span></div>
        <div class="info-row"><span class="info-row-label">${escapeHtml(t("home_label"))}</span><span class="info-row-val">${escapeHtml(trData(profile.home))}</span></div>
      </div>
    </div>

    <div class="section-heading">${escapeHtml(t("my_health"))}</div>
    <div class="pill-row">
      ${(profile.health || []).map((h) => `<span class="pill-tag" style="padding:7px 14px;font-size:0.9375rem;">${escapeHtml(trData(h))}</span>`).join("")}
    </div>

    <button class="menu-card" style="margin-top:16px;" type="button" data-nav="benefits">
      <span class="menu-card-body">
        <div class="menu-card-title" style="font-size:1.125rem;">${escapeHtml(t("my_benefits"))}</div>
        <div class="menu-card-sub">${escapeHtml(benefitsSummary().yearly_cash_label ? t("profile_benefits_total", { amount: benefitsSummary().yearly_cash_label }) : t("profile_benefits_sub"))}</div>
      </span>
      <span class="chevron-right">›</span>
    </button>

    <button class="text-action-center" type="button" id="editProfileBtn">
      ${escapeHtml(t("update_details"))}
    </button>

    <button class="text-action-center" style="color:var(--pink);margin-top:4px;" type="button" id="singpassLogoutBtn">
      ${escapeHtml(t("switch_sign_out"))}
    </button>
  `;
}

function renderAsk() {
  const res = appState.askResult || {
    question: t("default_question"),
    heading: `${t("greeting_prefix")}, ${trData(appState.data.profile.greeting_name || "Uncle Teo")}`,
    items: [
      { lead: t("tab_chas"), text: t("my_benefits_sub"), link_label: t("my_benefits"), link_route: "benefits" },
    ],
    ranked_benefits: ((appState.data.evaluated_benefits && appState.data.evaluated_benefits.ranked) || []).slice(0, 3),
    contacts: [],
    spoken_summary: t("my_benefits_sub"),
  };

  return `
    ${renderSubHeader({ navRoute: "home", labelKey: "home", showHome: false })}

    <div class="user-chat-row">
      <div class="user-chat-bubble">${escapeHtml(trData(res.question))}</div>
    </div>

    <div class="assistant-reply-card">
      <div class="title-row" style="align-items:center;margin-bottom:8px;">
        <h2 class="answer-heading" style="margin:0;">${escapeHtml(trData(res.heading))}</h2>
        <button class="speaker-btn" style="width:40px;height:40px;" type="button" data-speak="${escapeHtml(res.spoken_summary || res.heading)}" data-speak-lang="${escapeHtml(res.detected_language || "")}" aria-label="${escapeHtml(t("read_to_me"))}">
          ${speakerIconSvg()}
        </button>
      </div>
      <div class="step-list" style="margin-bottom:0;">
        ${(res.items || [])
          .map(
            (item, i) => `
          <div class="step-item">
            <span class="step-num">${i + 1}</span>
            <div>
              <strong>${escapeHtml(trData(item.lead))}</strong> — <span>${escapeHtml(trData(item.text))}</span>
              ${
                item.link_label && item.link_route
                  ? ` <button class="inline-link" type="button" data-nav="${escapeHtml(item.link_route)}">${escapeHtml(item.link_label)}</button>`
                  : ""
              }
            </div>
          </div>`
          )
          .join("")}
      </div>
    </div>

    ${
      res.ranked_benefits && res.ranked_benefits.length
        ? `<section class="ranked-benefits-section">
           <div class="section-heading">${escapeHtml(t("top_benefits_ranked"))}</div>
           ${res.ranked_benefits
             .map(
               (rb, idx) => `
             <div class="card" style="padding:12px 14px;margin-bottom:8px;">
               <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                 <div style="font-weight:800;font-size:1rem;">#${idx + 1} ${escapeHtml(rb.title)}</div>
                 <span class="status-chip eligible">${escapeHtml(rb.status_badge || t("eligible_short"))}</span>
               </div>
               <div class="card-sub" style="margin-top:4px;">${escapeHtml(rb.amount || "")}</div>
             </div>`
             )
             .join("")}
           </section>`
        : ""
    }

    ${
      res.contacts && res.contacts.length
        ? `<section class="useful-contacts-section">
           <div class="section-heading">${escapeHtml(t("useful_contacts"))}</div>
           ${res.contacts
             .map(
               (c) => `
             <button class="contact-mini-card" type="button" data-call-name="${escapeHtml(c.name)}" data-call-num="${escapeHtml(c.number)}">
               <div>
                 <div style="font-weight:800;font-size:1rem;">${escapeHtml(c.name)}</div>
                 <div class="card-sub">${escapeHtml(c.note || "")}</div>
               </div>
               <div class="hotline-num">${escapeHtml(c.number)}</div>
             </button>`
             )
             .join("")}
           </section>`
        : ""
    }

    <form class="type-bar" id="askTextForm">
      <input class="type-input" id="askTextInput" type="text" placeholder="${escapeHtml(t("type_placeholder"))}" required />
      <button class="send-btn" type="submit" aria-label="${escapeHtml(t("voice_ask_ganma"))}">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>
      </button>
    </form>
  `;
}

function renderScan() {
  return `
    ${renderSubHeader({ backRoute: "others", labelKey: "back", showHome: true })}
    <div class="title-row">
      <h1 class="page-title">${escapeHtml(t("scan_letter"))}</h1>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(t("scan_letter") + ". " + t("scan_sub"))}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>
    <p class="page-subtitle" style="margin-bottom:14px;">${escapeHtml(t("scan_sub"))}</p>

    <div class="viewfinder">
      <div class="viewfinder-frame">
        <span class="vf-corner tl" aria-hidden="true"></span>
        <span class="vf-corner tr" aria-hidden="true"></span>
        <span class="vf-corner bl" aria-hidden="true"></span>
        <span class="vf-corner br" aria-hidden="true"></span>
        <div class="doc-line short"></div>
        <div class="doc-line full"></div>
        <div class="doc-line full"></div>
        <div class="doc-line med"></div>
        <div class="doc-line full"></div>
        <button class="vf-camera-fab" type="button" id="vfCameraBtn" aria-label="${escapeHtml(t("take_photo"))}">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>
        </button>
      </div>
      <div style="font-size:0.9375rem;font-weight:700;color:var(--text);margin-top:8px;">${escapeHtml(t("fit_box"))}</div>
    </div>

    <button class="btn-blush" type="button" id="takePhotoBtn">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>
      <span>${escapeHtml(t("take_photo"))}</span>
    </button>

    <div class="or-divider">${escapeHtml(t("or_label"))}</div>

    <button class="btn-secondary" type="button" id="choosePhotoBtn">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
      <span>${escapeHtml(t("choose_photos"))}</span>
    </button>

    <input class="hidden-input" id="cameraFileInput" type="file" accept="image/*" capture="environment" />
    <input class="hidden-input" id="galleryFileInput" type="file" accept="image/*,.pdf" />

    <div class="scan-history-section">
      <div class="sample-strip-label">${escapeHtml(t("try_sample_label"))}</div>
      ${(() => {
        const history = appState.data.scanned_history || [];
        if (!history.length) {
          return `<div class="card"><p class="card-sub" style="margin:0;">${escapeHtml(t("scan_history_empty"))}</p></div>`;
        }
        return `<div class="scan-history-list">
          ${history
            .map((rec) => {
              const status = rec.scam_check?.status || "caution";
              const badgeLabel = rec.scam_check?.label || t("safety_check");
              const thumbHtml = rec.preview_data_url
                ? `<img class="scan-history-thumb" src="${escapeHtml(rec.preview_data_url)}" alt="${escapeHtml(t("photo_of_letter"))}" />`
                : `<span class="scan-history-thumb" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg></span>`;
              return `
                <div class="scan-history-card">
                  <button class="scan-history-open-btn" type="button" data-open-scan-id="${escapeHtml(rec.id)}">
                    ${thumbHtml}
                    <span class="scan-history-meta">
                      <div class="scan-history-title">${escapeHtml(trData(rec.sender || rec.filename || t("review_scanned_letter")))}</div>
                      <div class="scan-history-sub"><span>${escapeHtml(trData(rec.letter_type || ""))}</span>${rec.scanned_at ? ` · <span>${escapeHtml(trData(rec.scanned_at))}</span>` : ""}</div>
                      <span class="scan-status-pill ${escapeHtml(status)}">${escapeHtml(trData(badgeLabel))}</span>
                    </span>
                  </button>
                  <button class="todo-delete-btn" type="button" data-delete-scan-id="${escapeHtml(rec.id)}" aria-label="${escapeHtml(t("scan_history_delete"))}" title="${escapeHtml(t("scan_history_delete"))}">
                    ${trashIconSvg(16)}
                  </button>
                </div>`;
            })
            .join("")}
        </div>`;
      })()}
    </div>
  `;
}

function buildLetterSpeechText(letter) {
  const scam = letter.scam_check || { status: "safe", label: t("safety_check"), note: "" };
  const parts = [];
  if (scam.status === "warning") {
    parts.push(t("letter_speech_warning", { label: letterFieldText(scam.label || t("safety_check")) }));
  }
  if (letter.sender) {
    parts.push(t("letter_speech_from", { sender: letterFieldText(letter.sender) }));
  }
  if (letter.in_short) {
    parts.push(t("letter_speech_main", { summary: letterFieldText(letter.in_short) }));
  }
  if (letter.important) {
    parts.push(t("letter_speech_important", { important: letterFieldText(letter.important) }));
  }
  const steps = Array.isArray(letter.steps) ? letter.steps.filter(Boolean) : [];
  if (steps.length) {
    const stepLines = steps.map((st, idx) => t("letter_speech_step", { num: idx + 1, step: letterFieldText(st) }));
    parts.push(`${t("letter_speech_steps_intro")}\n${stepLines.join("\n")}`);
  }
  return parts.join("\n\n");
}

function renderLetterResult() {
  const letter = appState.scannedLetter;
  if (!letter) {
    return renderScan();
  }
  const scam = letter.scam_check || { status: "safe", label: t("safety_check"), note: "" };
  const keyInfo = letter.key_info || [];
  const photoSrc = letter.preview_data_url || appState.scannedPhotoUrl;
  const readText = buildLetterSpeechText(letter);

  return `
    ${renderSubHeader({ navRoute: "scan", labelKey: "scan_another", showHome: true })}
    <h1 class="page-title" style="margin-bottom:12px;">${escapeHtml(t("what_says"))}</h1>
    ${appState.translatingLetter ? `<div class="scam-banner safe" style="margin-bottom:10px;font-weight:700;">⏳ ${escapeHtml(t("translating_letter"))}</div>` : ""}
    ${appState.letterTranslationFailed && !appState.translatingLetter ? `<div class="scam-banner caution" role="status" style="margin-bottom:10px;">
      <div style="font-weight:700;">${escapeHtml(t("letter_translate_failed"))}</div>
      <button class="btn-sm-outline" type="button" id="retryLetterTranslateBtn" style="margin-top:8px;">${escapeHtml(t("voice_try_again"))}</button>
    </div>` : ""}

    <div class="result-doc-header">
      <button class="result-thumb-btn" type="button" id="thumbPreviewBtn" aria-label="${escapeHtml(t("see_photo"))}">
        ${
          photoSrc
            ? `<img class="result-thumb-img" src="${escapeHtml(photoSrc)}" alt="${escapeHtml(t("photo_of_letter"))}" />`
            : `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="var(--green)" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>`
        }
      </button>
      <div style="flex:1;min-width:0;">
        <div style="font-weight:800;font-size:1.0625rem;color:var(--text);">${escapeHtml(letterFieldText(letter.sender))}</div>
        <div class="card-sub"><span>${escapeHtml(letterFieldText(letter.letter_type))}</span> · <span>${escapeHtml(letterFieldText(letter.dated))}</span></div>
      </div>
    </div>

    <div class="scam-banner ${escapeHtml(scam.status || "caution")}">
      <div style="font-weight:900;font-size:1rem;">${scam.status === "warning" ? "⚠ " : scam.status === "safe" ? "✓ " : "ⓘ "}<span>${escapeHtml(letterFieldText(scam.label || t("safety_check")))}</span></div>
      ${scam.note ? `<div style="font-size:0.875rem;margin-top:4px;">${escapeHtml(letterFieldText(scam.note))}</div>` : ""}
    </div>

    <div class="simple-words-card">
      <div class="title-row" style="align-items:center;margin-bottom:6px;">
        <div class="section-heading" style="margin:0;">${escapeHtml(t("in_simple_words"))}</div>
        <button class="speaker-btn" style="width:40px;height:40px;" type="button" data-speak="${escapeHtml(readText)}" aria-label="${escapeHtml(t("read_to_me"))}">
          ${speakerIconSvg()}
        </button>
      </div>
      <p style="font-size:1.0625rem;margin:0;">${escapeHtml(letterFieldText(letter.in_short))}</p>
    </div>

    <div class="card">
      <div class="section-heading" style="margin:0 0 10px;">${escapeHtml(t("key_information"))}</div>
      <div class="meta-grid-2" style="margin:0 0 10px;">
        <div>
          <div class="meta-label">${escapeHtml(t("from_label"))}</div>
          <div class="meta-val">${escapeHtml(letterFieldText(letter.sender))}</div>
        </div>
        <div>
          <div class="meta-label">${escapeHtml(t("dated_label"))}</div>
          <div class="meta-val">${escapeHtml(letterFieldText(letter.dated))}</div>
        </div>
      </div>
      <div class="meta-label">${escapeHtml(t("letter_type_label"))}</div>
      <div class="meta-val">${escapeHtml(letterFieldText(letter.letter_type))}</div>
      ${
        keyInfo.length
          ? `<div class="meta-grid-2" style="margin-top:10px;">
               ${keyInfo
                 .map(
                   (k) => `<div><div class="meta-label">${escapeHtml(letterFieldText(k.label))}</div><div class="meta-val" style="font-size:0.9375rem;">${escapeHtml(letterFieldText(k.value))}</div></div>`
                 )
                 .join("")}
             </div>`
          : ""
      }
    </div>

    <div class="section-heading">${escapeHtml(t("what_to_do"))}</div>
    <div class="step-list" style="margin-bottom:12px;">
      ${(letter.steps || [])
        .map(
          (st, idx) => `
        <div class="step-item">
          <span class="step-num">${idx + 1}</span>
          <div>${escapeHtml(letterFieldText(st))}</div>
        </div>`
        )
        .join("")}
    </div>

    <div class="important-box">
      <span style="color:var(--pink);font-weight:900;font-size:1.25rem;">ⓘ</span>
      <div><strong>${escapeHtml(t("important_label"))}</strong> ${escapeHtml(letterFieldText(letter.important))}</div>
    </div>

    <button class="btn-primary" style="margin-bottom:10px;" type="button" id="addLetterTodoBtn">
      <span>☑ ${escapeHtml(t("add_to_todo"))}</span>
    </button>

    <div class="btn-row-2" style="margin-bottom:6px;">
      <button class="btn-sm-outline" type="button" id="askLetterBtn">${escapeHtml(t("ask_about_it"))}</button>
      <button class="btn-sm-outline" type="button" id="seeLetterPhotoBtn">${escapeHtml(t("see_photo"))}</button>
    </div>
  `;
}

function hotlineStatusBadge(entry) {
  const status = entry && entry.open_status;
  if (!status) return "";
  const styles = {
    always: "background:#E6F4EA;color:#1E6B34;",
    open: "background:#E6F4EA;color:#1E6B34;",
    closed: "background:#F1F1F1;color:#5B5B5B;",
  };
  const labels = { always: t("hl_always"), open: t("hl_open"), closed: t("hl_closed") };
  const dot = status === "closed" ? "○" : "●";
  return `<span class="hotline-status hotline-status-${escapeHtml(status)}" style="display:inline-block;margin-top:4px;padding:2px 8px;border-radius:999px;font-size:0.8125rem;font-weight:800;${styles[status] || ""}">${dot} ${escapeHtml(labels[status] || "")}</span>`;
}

function hotlineHoursLine(entry) {
  if (!entry || !entry.hours) return "";
  return `<div class="card-sub" style="font-size:0.8125rem;">${escapeHtml(trData(entry.hours))}</div>`;
}

function renderHotlines() {
  const h = appState.data.hotlines;
  const spoken = t("hotlines_spoken");
  return `
    ${renderSubHeader({ backRoute: "others", labelKey: "back", showHome: true })}
    <div class="title-row">
      <h1 class="page-title">${escapeHtml(t("get_help_phone"))}</h1>
      <button class="speaker-btn" type="button" data-speak="${escapeHtml(spoken)}" aria-label="${escapeHtml(t("read_to_me"))}">
        ${speakerIconSvg()}
      </button>
    </div>
    <p class="page-subtitle" style="margin-bottom:10px;">${escapeHtml(t("tap_call"))}</p>

    <div class="section-heading" style="color:var(--red-singpass);margin-top:8px;">${escapeHtml(t("emergency_heading"))}</div>
    <div class="emergency-grid">
      ${h.emergency
        .map(
          (e) => `
        <button class="emergency-card" type="button" data-call-name="${escapeHtml(trData(e.name))}" data-call-num="${escapeHtml(e.number)}">
          <div class="emergency-num">${escapeHtml(e.number)}</div>
          <div class="emergency-label">${escapeHtml(trData(e.name))}</div>
          ${hotlineStatusBadge(e)}
        </button>`
        )
        .join("")}
    </div>

    <button class="non-emerg-card" type="button" data-call-name="${escapeHtml(trData(h.non_emergency.name))}" data-call-num="${escapeHtml(h.non_emergency.number)}">
      <div>
        <div style="font-weight:800;font-size:1.0625rem;">${escapeHtml(trData(h.non_emergency.name))}</div>
        <div class="card-sub">${escapeHtml(trData(h.non_emergency.description))}</div>
        ${hotlineStatusBadge(h.non_emergency)}
      </div>
      <div style="font-size:1.375rem;font-weight:900;color:var(--pink);">${escapeHtml(h.non_emergency.number)}</div>
    </button>

    <div class="section-heading">${escapeHtml(t("care_seniors_heading"))}</div>
    <div class="card">
      <div style="font-weight:800;font-size:1.125rem;">${escapeHtml(trData(h.care_for_seniors.name))}</div>
      <p style="margin:6px 0;font-size:0.9375rem;color:var(--text-muted);">${escapeHtml(trData(h.care_for_seniors.description))}</p>
      <p style="margin:0 0 6px;font-size:0.875rem;color:var(--text-muted);">${escapeHtml(trData(h.care_for_seniors.hours || ""))}</p>
      <div style="margin:0 0 12px;">${hotlineStatusBadge(h.care_for_seniors)}</div>
      <button class="btn-primary" style="font-size:1.1875rem;" type="button" data-call-name="${escapeHtml(trData(h.care_for_seniors.name))}" data-call-num="${escapeHtml(h.care_for_seniors.number)}">
        📞 <span>${escapeHtml(h.care_for_seniors.number)}</span>
      </button>
    </div>

    <div class="section-heading">${escapeHtml(t("my_benefits"))}</div>
    ${h.my_benefits
      .map(
        (b) => `
      <button class="hotline-row" type="button" data-call-name="${escapeHtml(trData(b.name))}" data-call-num="${escapeHtml(b.number)}">
        <div>
          <div style="font-weight:800;font-size:1.0625rem;">${escapeHtml(trData(b.name))}</div>
          <div class="card-sub">${escapeHtml(trData(b.description))}</div>
          ${hotlineHoursLine(b)}
          ${hotlineStatusBadge(b)}
        </div>
        <div class="hotline-num">${escapeHtml(b.number)}</div>
      </button>`
      )
      .join("")}

    <div class="section-heading">${escapeHtml(t("other_support_heading"))}</div>
    ${h.other_support
      .map(
        (b) => `
      <button class="hotline-row" type="button" data-call-name="${escapeHtml(trData(b.name))}" data-call-num="${escapeHtml(b.number)}">
        <div>
          <div style="font-weight:800;font-size:1.0625rem;">${escapeHtml(trData(b.name))}</div>
          <div class="card-sub">${escapeHtml(trData(b.description))}</div>
          ${hotlineHoursLine(b)}
          ${hotlineStatusBadge(b)}
        </div>
        <div class="hotline-num">${escapeHtml(b.number)}</div>
      </button>`
      )
      .join("")}

    <p class="card-sub" style="margin-top:12px;">${escapeHtml(t("toll_free_note"))}</p>
  `;
}

function render() {
  const container = document.getElementById("screenContainer");
  let html = "";
  switch (appState.route) {
    case "login":
      html = renderLogin();
      break;
    case "todos":
      html = renderTodos();
      break;
    case "others":
      html = renderOthers();
      break;
    case "benefits":
      html = renderBenefits();
      break;
    case "profile":
      html = renderProfile();
      break;
    case "ask":
      html = renderAsk();
      break;
    case "scan":
      html = renderScan();
      break;
    case "letter-result":
      html = renderLetterResult();
      break;
    case "hotlines":
      html = renderHotlines();
      break;
    default:
      html = renderHome();
  }
  const activeLang = appState.data.language || "en";
  document.documentElement.lang = activeLang;
  container.innerHTML = html;
  applyCachedAutoTranslationsToDom(container, activeLang);
  if (window.location.hash !== `#${appState.route}`) {
    window.history.replaceState(window.history.state, "", `#${appState.route}`);
  }
  document.getElementById("appShell").classList.toggle("home-route", appState.route === "home");
  document.getElementById("appShell").classList.toggle("login-route", appState.route === "login");
  updateBottomNav();
  bindDynamicHandlers();
  scheduleAdaptivePageTranslate(activeLang);
}

/* ---------- Modals & Actions ---------- */

function openModal(html, labelledBy = null, describedBy = null) {
  const backdrop = document.getElementById("modalBackdrop");
  const content = document.getElementById("modalContent");
  content.innerHTML = html;
  if (labelledBy) {
    backdrop.removeAttribute("aria-label");
    backdrop.setAttribute("aria-labelledby", labelledBy);
  } else {
    backdrop.removeAttribute("aria-labelledby");
    backdrop.setAttribute("aria-label", "Dialog");
  }
  if (describedBy) {
    backdrop.setAttribute("aria-describedby", describedBy);
  } else {
    backdrop.removeAttribute("aria-describedby");
  }
  backdrop.classList.remove("hidden");
  const modalLang = appState.data.language || "en";
  applyCachedAutoTranslationsToDom(content, modalLang);
  scheduleAdaptivePageTranslate(modalLang, content);
}

function closeModal() {
  const voiceState = appState.voiceAssistant;
  const voiceReturnFocus = voiceState.active ? voiceState.returnFocus : null;
  if (voiceState.active) {
    voiceState.active = false;
    voiceState.state = "idle";
    voiceState.cancel?.();
    stopSpeech();
    voiceState.toggle = null;
    voiceState.stop = null;
    voiceState.cancel = null;
    voiceState.returnFocus = null;
    voiceState.abortController?.abort();
    voiceState.abortController = null;
    voiceState.requestInFlight = false;
  }
  const backdrop = document.getElementById("modalBackdrop");
  backdrop.classList.add("hidden");
  backdrop.classList.remove("voice-hold-backdrop");
  document.getElementById("modalContent").classList.remove(
    "voice-assistant-sheet",
    "voice-hold-sheet",
    "voice-listening",
    "voice-processing"
  );
  document.getElementById("modalContent").innerHTML = "";
  backdrop.removeAttribute("aria-labelledby");
  backdrop.removeAttribute("aria-describedby");
  backdrop.setAttribute("aria-label", "Dialog");
  if (textSizeSettingsTrigger) {
    textSizeSettingsTrigger = null;
    const trigger = document.getElementById("textSizeSettingsBtn");
    if (trigger) {
      trigger.setAttribute("aria-expanded", "false");
      trigger.focus();
    }
  } else if (voiceReturnFocus?.isConnected) {
    voiceReturnFocus.focus();
  }
  updateBottomNav();
}

function openTextSizeSettings(trigger) {
  textSizeSettingsTrigger = trigger;
  trigger.setAttribute("aria-expanded", "true");
  openModal(renderTextSizeSettingsPanel(), "textSizeSettingsTitle", "textSizeSettingsDescription");

  document.querySelectorAll('input[name="appTextSize"]').forEach((input) => {
    input.addEventListener("change", () => {
      if (!input.checked) return;
      applyTextSizePreference(input.value, true);
      document.querySelectorAll(".text-size-option").forEach((option) => {
        option.classList.toggle("selected", option.contains(input));
      });
    });
  });

  document.getElementById("closeTextSizeSettingsBtn").addEventListener("click", closeModal);
  document.querySelector('input[name="appTextSize"]:checked')?.focus();
}

async function askAssistant(question, letterContext = null, options = {}) {
  if (!question || !question.trim()) return;
  if (!options.silent) showToast(t("thinking_toast"));
  try {
    const historyPayload = (appState.askHistory || [])
      .slice(-4)
      .filter((turn) => turn && typeof turn.question === "string" && turn.question.trim())
      .map((turn) => ({
        question: turn.question.trim().slice(0, 200),
        heading: String(turn.heading || "").slice(0, 160),
        summary: String(turn.spoken_summary || "").slice(0, 300),
      }));
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: options.signal,
      body: JSON.stringify({
        question: question.trim(),
        language: appState.data.language,
        letter_context: safeLetterContext(letterContext),
        page_context: options.pageContext || currentVoicePageContext(),
        history: options.forceLanguage ? [] : historyPayload,
        defer_actions: Boolean(options.deferActions),
        force_language: Boolean(options.forceLanguage),
      }),
    });
    if (!res.ok) throw new Error(`Assistant request failed with HTTP ${res.status}.`);
    const data = await res.json();
    if (options.signal?.aborted) return null;
    if (Array.isArray(data.todos)) {
      appState.data.todos = data.todos;
    }
    const allowedRoutes = new Set(["home", "todos", "others", "benefits", "profile", "scan", "hotlines"]);
    if (
      options.voiceAssistant &&
      data.action?.type === "navigate" &&
      allowedRoutes.has(data.action.route)
    ) {
      closeGlobalVoiceAssistant();
      navigate(data.action.route);
      if (data.spoken_summary) speakText(data.spoken_summary, null, data.detected_language);
      return data;
    }
    if (options.voiceAssistant && data.action?.type === "read_page") {
      const screen = document.getElementById("screenScroll");
      const readable = screen?.cloneNode(true);
      readable?.querySelectorAll("button, input, select, textarea, [aria-hidden='true'], .speaker-btn").forEach((el) => el.remove());
      const pageText = readable?.innerText?.trim().slice(0, 6000) || "";
      closeGlobalVoiceAssistant();
      if (pageText) speakText(pageText, null, data.detected_language || appState.data.language);
      else showToast(t("voice_no_speech"));
      return data;
    }
    if (options.voiceAssistant && data.action?.type === "set_text_size") {
      const allowedSizes = new Set(["normal", "large", "extraLarge"]);
      if (allowedSizes.has(data.action.size)) applyTextSizePreference(data.action.size, true);
    }
    if (options.voiceAssistant) {
      if (letterContext) data.letter_context = safeLetterContext(letterContext);
      if (!data.needs_repeat) {
        appState.askHistory.push(data);
        appState.askResult = data;
      }
      showGlobalVoiceAnswer(question, data);
      return data;
    }
    if (!options.keepRoute && data.action && (data.action.type === "navigate" || data.action.type === "add_todo") && data.action.route) {
      showToast(data.spoken_summary || data.action.label || data.action.route);
      navigate(data.action.route);
      return data;
    }
    if (data.needs_repeat && data.spoken_summary && !options.silent) {
      speakText(data.spoken_summary, null, data.detected_language || appState.data.language || "en");
    }
    if (letterContext) data.letter_context = letterContext;
    appState.askResult = data;
    if (!options.keepRoute) {
      appState.askHistory.push(data);
      navigate("ask");
    }
    return data;
  } catch (err) {
    if (options.signal?.aborted) return null;
    console.error("Assistant request failed.", err);
    if (options.voiceAssistant) {
      showGlobalVoiceError();
    } else if (!options.silent) {
      showToast(t("could_not_reach"));
    }
    return null;
  }
}

function safeLetterContext(letter) {
  if (!letter || typeof letter !== "object") return null;
  const allowedFields = ["id", "sender", "dated", "letter_type", "in_short", "steps", "important", "scam_check", "key_info", "suggested_todo"];
  return Object.fromEntries(allowedFields.filter((key) => key in letter).map((key) => [key, letter[key]]));
}

function currentVoicePageContext() {
  const context = { route: appState.route, text_size: appState.textSize };
  if (appState.route === "todos") {
    const todos = (appState.data.todos || []).filter((todo) => !todo.done);
    context.filter = appState.todoFilter || "all";
    context.items = todos.slice(0, 6).map((todo) => ({
      title: trData(todo.title),
      date: trData(todo.due_date || t("soon")),
      where: trData(todo.where || t("polyclinic_default")),
    }));
  } else if (appState.route === "benefits") {
    const ranked = (appState.data.evaluated_benefits?.ranked || [])
      .filter((benefit) => benefit.eligible && (appState.benefitTab === "all" || benefit.category === appState.benefitTab))
      .slice(0, 6);
    context.filter = appState.benefitTab || "all";
    context.summary = String(benefitsSummary().yearly_cash_label || "").slice(0, 120);
    context.items = ranked.map((benefit) => ({
      title: benefit.title,
      category: benefit.category,
      amount: benefit.amount || "",
      summary: benefit.description || benefit.subtitle || "",
      status: benefit.status_badge || "",
    }));
  } else if (appState.route === "scan" || appState.route === "letter-result") {
    if (!appState.scannedLetter) context.selected_item = null;
  } else if (appState.route === "ask" && appState.askResult) {
    context.selected_item = {
      title: appState.askResult.heading || "",
      summary: (appState.askResult.items || []).map((item) => `${item.lead}: ${item.text}`).join(" ").slice(0, 500),
    };
  }
  return context;
}

function showGlobalVoiceError(message = t("could_not_reach")) {
  const state = appState.voiceAssistant;
  if (!state.active) return;
  state.state = "error";
  updateBottomNav();
  const title = document.getElementById("voiceAssistantTitle");
  if (title) title.textContent = t("voice_error_title");
  const status = document.getElementById("voiceStatusText");
  if (status) status.textContent = message;
  const tryAgainBtn = document.getElementById("voiceTryAgainBtn");
  if (tryAgainBtn) tryAgainBtn.classList.remove("hidden");
}

function showGlobalVoiceAnswer(question, result) {
  const content = document.getElementById("modalContent");
  if (!content || !appState.voiceAssistant.active) return;
  const state = appState.voiceAssistant;
  const rawTodo = result.action?.type === "add_todo" ? result.action.todo : null;
  const actionTodo = rawTodo && typeof rawTodo === "object" && typeof rawTodo.title === "string" && rawTodo.title.trim()
    ? {
        title: rawTodo.title.trim().slice(0, 160),
        due_date: typeof rawTodo.due_date === "string" ? rawTodo.due_date.slice(0, 100) : "",
        where: typeof rawTodo.where === "string" ? rawTodo.where.slice(0, 120) : "",
        frequency: typeof rawTodo.frequency === "string" ? rawTodo.frequency.slice(0, 40) : "",
        tags: Array.isArray(rawTodo.tags) ? rawTodo.tags.filter((tag) => typeof tag === "string").slice(0, 8) : [],
      }
    : null;
  const allowedActionRoutes = new Set(["home", "todos", "others", "benefits", "profile", "scan", "hotlines"]);
  const suggestedActions = (Array.isArray(result.items) ? result.items : [])
    .filter((item) => item && allowedActionRoutes.has(item.link_route) && typeof item.link_label === "string" && item.link_label.trim())
    .slice(0, 3);
  state.state = actionTodo ? "confirmation" : "answer";
  updateBottomNav();

  content.innerHTML = `
    <div class="voice-answer-panel">
      <div class="voice-assistant-header">
        <h2 class="page-title" id="voiceAssistantTitle">${escapeHtml(state.state === "confirmation" ? t("voice_confirm_todo_title") : t("voice_answer_title"))}</h2>
        <button class="speaker-btn" type="button" id="voiceAnswerSpeakBtn" aria-label="${escapeHtml(t("read_to_me"))}">${speakerIconSvg()}</button>
      </div>
      <p class="voice-question-text">${escapeHtml(trData(question))}</p>
      ${
        actionTodo
          ? `<div class="card voice-confirm-card">
               <strong>${escapeHtml(trData(actionTodo.title))}</strong>
               <span>${escapeHtml(trData(actionTodo.due_date || "Soon"))} · ${escapeHtml(trData(actionTodo.where || "To confirm"))}${actionTodo.frequency && actionTodo.frequency !== "One-time" ? ` · ${escapeHtml(trData(actionTodo.frequency))}` : ""}</span>
               <div class="btn-row-2">
                 <button class="btn-sm-solid" type="button" id="confirmVoiceTodoBtn">${escapeHtml(t("voice_confirm_todo"))}</button>
                 <button class="btn-sm-outline" type="button" id="cancelVoiceTodoBtn">${escapeHtml(t("cancel"))}</button>
               </div>
             </div>`
          : `<h3 class="answer-heading">${escapeHtml(trData(result.heading || t("voice_answer_title")))}</h3>
             <div class="step-list">
               ${(result.items || []).slice(0, 4).map((item, index) => `
                 <div class="step-item">
                   <span class="step-num">${index + 1}</span>
                   <div><strong>${escapeHtml(trData(item.lead || ""))}</strong> <span>${escapeHtml(trData(item.text || ""))}</span></div>
                 </div>`).join("")}
             </div>`
      }
      ${suggestedActions.length ? `<div class="voice-suggested-actions">${suggestedActions.map((item) => `<button class="btn-sm-outline" type="button" data-voice-nav="${escapeHtml(item.link_route)}">${escapeHtml(trData(item.link_label))}</button>`).join("")}</div>` : ""}
      <p class="card-sub" id="voiceStatusText" role="status" aria-live="polite">${escapeHtml(actionTodo ? t("voice_confirm_todo_prompt", { title: trData(actionTodo.title) }) : trData(result.spoken_summary || ""))}</p>
      <div class="voice-answer-actions">
        <button class="btn-sm-outline" type="button" id="voiceReplayBtn">${escapeHtml(t("voice_replay"))}</button>
        <button class="btn-sm-outline" type="button" id="voiceStopReadingBtn">${escapeHtml(t("voice_stop_reading"))}</button>
        <button class="btn-sm-outline" type="button" id="voiceAskAgainBtn">${escapeHtml(t("voice_ask_again"))}</button>
        <button class="btn-sm-outline" type="button" id="closeVoiceAssistantBtn">${escapeHtml(t("close"))}</button>
      </div>
    </div>`;

  const modalLang = appState.data.language || "en";
  applyCachedAutoTranslationsToDom(content, modalLang);
  scheduleAdaptivePageTranslate(modalLang, content);
  const summary = actionTodo
    ? t("voice_confirm_todo_prompt", { title: trData(actionTodo.title) })
    : trData(result.spoken_summary || result.heading || "");
  const speakAnswer = () => speakText(summary, document.getElementById("voiceAnswerSpeakBtn"), result.detected_language || appState.data.language);
  document.getElementById("voiceAnswerSpeakBtn").addEventListener("click", speakAnswer);
  document.getElementById("voiceReplayBtn").addEventListener("click", () => {
    stopSpeech();
    speakAnswer();
  });
  document.getElementById("voiceStopReadingBtn").addEventListener("click", stopSpeech);
  document.getElementById("voiceAskAgainBtn").addEventListener("click", () => openVoiceModal("ask"));
  document.getElementById("closeVoiceAssistantBtn").addEventListener("click", closeGlobalVoiceAssistant);
  content.querySelectorAll("[data-voice-nav]").forEach((button) => {
    button.addEventListener("click", () => {
      const route = button.getAttribute("data-voice-nav");
      if (!allowedActionRoutes.has(route)) return;
      closeGlobalVoiceAssistant();
      navigate(route);
    });
  });
  document.getElementById("confirmVoiceTodoBtn")?.addEventListener("click", async () => {
    const button = document.getElementById("confirmVoiceTodoBtn");
    if (!button || state.requestInFlight) return;
    state.requestInFlight = true;
    button.disabled = true;
    const added = await createTodo(
      actionTodo.title,
      actionTodo.due_date || "Soon",
      actionTodo.where || "To confirm",
      actionTodo.frequency || "One-time",
      actionTodo.tags
    );
    state.requestInFlight = false;
    if (added.ok) {
      state.state = "answer";
      setVoiceAssistantStatus(t("todo_added_toast"));
      if (appState.route === "todos") render();
    } else {
      button.disabled = false;
      showGlobalVoiceError(added.error || t("todo_add_error"));
    }
  });
  document.getElementById("cancelVoiceTodoBtn")?.addEventListener("click", () => {
    showGlobalVoiceAnswer(question, { ...result, action: null, heading: t("voice_todo_cancelled"), spoken_summary: t("voice_todo_cancelled"), items: [] });
  });
  if (summary) {
    stopSpeech();
    speakAnswer();
  }
}

function setVoiceAssistantStatus(message, state = "listening") {
  appState.voiceAssistant.state = state;
  updateBottomNav();
  const status = document.getElementById("voiceStatusText");
  if (status) status.textContent = message;
}

function closeGlobalVoiceAssistant() {
  const state = appState.voiceAssistant;
  if (!state.active) return;
  const returnFocus = state.returnFocus;
  state.abortController?.abort();
  state.abortController = null;
  state.cancel?.();
  stopSpeech();
  state.active = false;
  state.state = "idle";
  state.toggle = null;
  state.stop = null;
  state.cancel = null;
  state.returnFocus = null;
  state.requestInFlight = false;
  closeModal();
  updateBottomNav();
  if (returnFocus?.isConnected) returnFocus.focus();
}

function toggleGlobalVoiceAssistant(restart = false, options = {}) {
  const state = appState.voiceAssistant;
  if (state.active && !restart) {
    state.toggle?.();
    return;
  }
  if (state.active) closeGlobalVoiceAssistant();
  stopSpeech();
  state.returnFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  openVoiceModal("ask", { global: true, ...options });
}

function ensureLetterFamilyKey(letter) {
  if (!letter || typeof letter !== "object") return "";
  if (letter.id) return `id:${letter.id}`;
  if (letter.scan_history_id) return `scan:${letter.scan_history_id}`;
  if (!letter._cacheGroup) {
    appState._letterSeq = (appState._letterSeq || 0) + 1;
    letter._cacheGroup = `tmp:${appState._letterSeq}`;
  }
  return letter._cacheGroup;
}

function getCachedLetterForLang(letter, language) {
  const key = ensureLetterFamilyKey(letter);
  return key ? appState.letterLangCache[`${key}|${language}`] || null : null;
}

function storeCachedLetterForLang(letter, language, value) {
  const key = ensureLetterFamilyKey(letter);
  if (!key || !value || typeof value !== "object") return;
  value._cacheGroup = value._cacheGroup || key;
  appState.letterLangCache[`${key}|${language}`] = value;
}

const LETTER_TRANSLATE_TIMEOUT_MS = 45000;

/**
 * Make `letter` the current scan result and the original that later language switches translate from.
 * cacheAsOriginal=false for history entries: the app receives those already adapted to the current
 * language, so they mustn't be cached as the original (the server looks up the stored original by id).
 */
function setScannedLetterOriginal(letter, { cacheAsOriginal = true } = {}) {
  appState.letterOriginal = letter;
  appState.scannedLetter = letter;
  appState.letterTranslationFailed = false;
  appState.translatingLetter = false;
  if (letter && cacheAsOriginal) {
    storeCachedLetterForLang(letter, letter.source_language || appState.data.language || "en", letter);
  }
}

/**
 * Show the scanned letter in `language`. Always sends the original (not the version on
 * screen) so translations never stack. Only complete translations are cached; if the
 * server can't translate the whole letter, or the request fails, the original is shown
 * with a retry banner instead of a mix of languages.
 */
async function translateScannedLetter(language) {
  const source = appState.letterOriginal || appState.scannedLetter;
  if (!source) return;
  const cached = getCachedLetterForLang(source, language);
  if (cached) {
    appState.scannedLetter = cached;
    appState.letterTranslationFailed = false;
    appState.translatingLetter = false;
    return;
  }
  appState.translatingLetter = true;
  appState.letterTranslationFailed = false;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), LETTER_TRANSLATE_TIMEOUT_MS);
  try {
    const res = await fetch("/api/translate-letter", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ letter: source, language }),
      signal: controller.signal,
    });
    if (!res.ok) throw new Error(`translate-letter ${res.status}`);
    const next = await res.json();
    if ((appState.data.language || "en") !== language) return; // switched again meanwhile
    appState.scannedLetter = next;
    if (next.translation_status === "unavailable") {
      appState.letterTranslationFailed = true;
    } else {
      storeCachedLetterForLang(source, language, next);
    }
  } catch (_) {
    if ((appState.data.language || "en") === language) {
      appState.scannedLetter = source;
      appState.letterTranslationFailed = true;
    }
  } finally {
    clearTimeout(timer);
    appState.translatingLetter = false;
  }
}

/** Letter text for the result screen: shown exactly as written when we're showing an untranslated original. */
function letterFieldText(value) {
  return appState.letterTranslationFailed ? String(value ?? "") : trData(value);
}

async function applyLanguageChange(language) {
  stopSpeech();
  appState.data.language = language;
  appState.switchingLanguage = true;
  document.documentElement.lang = language;

  let letterPromise = Promise.resolve();
  if (appState.scannedLetter) {
    letterPromise = translateScannedLetter(language).finally(() => render());
  }
  render();

  try {
    const langPromise = fetch("/api/language", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ language }),
    }).then(async (res) => {
      if (!res.ok) return;
      const payload = await res.json();
      if (payload.evaluated_benefits) appState.data.evaluated_benefits = payload.evaluated_benefits;
      if (payload.hotlines) appState.data.hotlines = payload.hotlines;
      if (payload.sample_letters) appState.samples = payload.sample_letters;
      if (payload.todos) appState.data.todos = payload.todos;
      if (Array.isArray(payload.scanned_history)) appState.data.scanned_history = payload.scanned_history;
      render();
    });

    let askPromise = Promise.resolve();
    if (appState.askResult && appState.askResult.question) {
      const nextLetterCtx = appState.askResult.letter_context
        ? (appState.scannedLetter || appState.askResult.letter_context)
        : null;
      const runAsk = askAssistant(
        appState.askResult.question,
        nextLetterCtx,
        { silent: true, keepRoute: true, deferActions: true, forceLanguage: true }
      );
      if (appState.route === "ask") {
        askPromise = runAsk;
      } else {
        runAsk.then(() => render()).catch(() => {});
      }
    }

    await Promise.all([langPromise, letterPromise, askPromise]);
  } catch (_) {}

  appState.switchingLanguage = false;
  appState.translatingLetter = false;
  render();
  showToast(t("lang_switched"));
}

function openVoiceModal(mode = "ask", options = {}) {
  const isTodo = mode === "todo";
  const globalMode = Boolean(options.global);
  const holdToTalk = Boolean(options.holdToTalk);
  const voiceState = appState.voiceAssistant;
  const pageContext = globalMode ? currentVoicePageContext() : null;
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const isLocalhost = ["localhost", "127.0.0.1", "::1"].includes(window.location.hostname);
  const secureMicContext = Boolean(window.isSecureContext || isLocalhost);
  const canRequestAudio = Boolean(secureMicContext && navigator.mediaDevices?.getUserMedia);
  const canRecordAudio = Boolean(canRequestAudio && window.MediaRecorder);
  const useAutoDetectMic = Boolean(appState.data && appState.data.voice_auto_detect && canRecordAudio);
  const greetingName = trData(appState.data.profile.greeting_name || "Uncle Teo");
  let recognition = null;
  let receivedFinalResult = false;
  let latestTranscript = "";
  let recognitionFailed = false;
  let intentionalStop = false;
  let globalStopRequested = false;
  let transcriptSubmitted = false;
  let retriedFallbackLang = false;
  let mediaStream = null;
  let mediaRecorder = null;
  let audioChunks = [];
  let transcribeOnStop = false;
  let autoSubmitOnTranscript = false;
  let recordingTimeout = null;
  let recordingCountdownTimer = null;
  let vadInterval = null;
  let audioCtx = null;
  let transcriptionAbortController = null;
  let recordingStarting = false;
  let cancelRecordingStart = false;
  let recordingStartedAt = 0;
  let todoTitleEdited = false;
  let todoWhenEdited = false;
  let todoWhereEdited = false;
  let parsedTodoMeta = null;
  let hasParsedTodo = false;
  if (globalMode) {
    voiceState.active = true;
    voiceState.state = "requesting";
    voiceState.requestInFlight = false;
    if (!voiceState.returnFocus) {
      voiceState.returnFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    }
  }

  const setVoiceStatus = (message, nextState = null) => {
    const status = document.getElementById("voiceStatusText");
    if (status) status.textContent = message;
    const title = document.getElementById("voiceAssistantTitle");
    if (nextState && globalMode && voiceState.active) {
      voiceState.state = nextState;
      updateBottomNav();
    }
    if (nextState) {
      const content = document.getElementById("modalContent");
      content?.classList.toggle("voice-listening", nextState === "listening");
      content?.classList.toggle("voice-processing", nextState === "processing");
    }
    if (title && nextState) {
      if (holdToTalk) {
        const titleText = {
          requesting: t("voice_starting_title"),
          listening: t("voice_listening_state"),
          processing: t("voice_processing_state"),
          error: t("voice_error_title"),
        }[nextState];
        if (titleText) title.textContent = titleText;
      } else if (!isTodo) {
        title.textContent = nextState === "listening"
          ? t("voice_listening", { name: greetingName })
          : nextState === "error" || nextState === "requesting"
            ? nextState === "error" ? t("voice_error_title") : t("voice_starting_title")
            : title.textContent;
      }
    }
    if (globalMode && voiceState.active && !nextState) updateBottomNav();
  };
  const setVoiceError = (message) => {
    if (globalMode) {
      showGlobalVoiceError(message === t("voice_no_speech") ? t("voice_record_too_short") : message);
    } else setVoiceStatus(message, "error");
    if (message === t("voice_permission_denied") || message === t("voice_mic_secure")) {
      const notice = document.getElementById("voiceRecordNotice");
      if (notice) notice.textContent = t("voice_permission_help");
    }
  };

  openModal(`
    <div class="${globalMode ? "voice-global-modal voice-hold-modal" : "voice-standard-modal"}" style="text-align:center;">
      ${globalMode
        ? `<div class="listening-pulse" aria-hidden="true">${micIconSvg(34)}</div>`
        : `<button class="listening-pulse" type="button" id="voiceMicBtn" aria-label="${escapeHtml(t("tap_to_speak"))}" aria-pressed="false">${micIconSvg(34)}</button>`}
      <h2 id="voiceAssistantTitle" style="margin:0 0 6px;font-size:1.4375rem;">${isTodo ? escapeHtml(t("voice_say_todo")) : escapeHtml(t("voice_starting_title"))}</h2>
      <p class="card-sub" id="voiceStatusText" role="status" aria-live="polite" style="margin-bottom:10px;">
        ${escapeHtml(t("voice_requesting_mic"))}
      </p>
      <div class="voice-progress-wrap hidden" id="voiceRecordProgressWrap" aria-hidden="true">
        <div class="voice-progress-track"><div class="voice-progress-fill" id="voiceRecordProgressBar"></div></div>
        <div class="voice-progress-meta" id="voiceRecordCountdown">30s</div>
      </div>
      ${globalMode ? "" : `<form id="voiceFallbackForm">
        <div class="form-field" style="text-align:left;">
          <input id="voiceInputBox" type="text" placeholder="${escapeHtml(isTodo ? t("voice_todo_placeholder") : t("voice_ask_placeholder"))}" required />
        </div>
        <div style="margin:10px 0 12px;">
          <button class="btn-sm-outline" style="width:100%;min-height:48px;" type="button" id="recordVoiceBtn">${escapeHtml(t("voice_record_audio"))}</button>
          <p class="card-sub" id="voiceRecordNotice" style="margin:8px 0 0;">${escapeHtml(t("voice_record_notice"))}</p>
        </div>
        ${
          isTodo
            ? `<div class="meta-grid-2 voice-todo-fields">
                 <div class="form-field"><label for="todoDueInput">${escapeHtml(t("voice_when"))}</label><input id="todoDueInput" type="text" /></div>
                 <div class="form-field"><label for="todoWhereInput">${escapeHtml(t("voice_where"))}</label><input id="todoWhereInput" type="text" /></div>
               </div>`
            : ""
        }
        <div class="btn-row-2">
          <button class="btn-sm-outline" type="button" id="cancelVoiceModal">${escapeHtml(globalMode ? t("voice_cancel_assistant") : t("cancel"))}</button>
          <button class="btn-sm-solid" type="submit" id="voiceSubmitBtn">${escapeHtml(isTodo ? t("voice_add_todo") : t("voice_ask_ganma"))}</button>
        </div>
      </form>`}
    </div>
  `, "voiceAssistantTitle", "voiceStatusText");
  if (globalMode) {
    const content = document.getElementById("modalContent");
    content.classList.add("voice-assistant-sheet");
    if (holdToTalk) {
      content.classList.add("voice-hold-sheet");
      document.getElementById("modalBackdrop").classList.add("voice-hold-backdrop");
    }
    updateBottomNav();
  }

  const stopRec = () => {
    intentionalStop = true;
    if (recognition) {
      const activeRecognition = recognition;
      recognition = null;
      activeRecognition.onend = null;
      activeRecognition.onerror = null;
      try { activeRecognition.stop(); } catch (_) {}
    }
  };

  if (isTodo) {
    document.getElementById("voiceInputBox")?.addEventListener("input", () => {
      todoTitleEdited = true;
      parsedTodoMeta = null;
    });
    document.getElementById("todoDueInput")?.addEventListener("input", () => { todoWhenEdited = true; });
    document.getElementById("todoWhereInput")?.addEventListener("input", () => { todoWhereEdited = true; });
  }

  let todoParseInFlight = false;
  const parseTodoTranscript = async (rawText) => {
    const text = (rawText || "").trim();
    if (!text || todoParseInFlight) return;
    todoParseInFlight = true;
    parsedTodoMeta = null;
    setVoiceStatus(t("voice_transcribing"));
    const now = new Date();
    const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
    try {
      const response = await fetch("/api/todos/parse", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language: appState.data.language || "en", today }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok || !result.todo) {
        throw new Error(result.error || `To-do parsing failed with HTTP ${response.status}.`);
      }
      const taskInput = document.getElementById("voiceInputBox");
      const whenInput = document.getElementById("todoDueInput");
      const whereInput = document.getElementById("todoWhereInput");
      if (taskInput && !todoTitleEdited) taskInput.value = result.todo.title || text;
      if (whenInput && !todoWhenEdited) whenInput.value = result.todo.due_date || "";
      if (whereInput && !todoWhereEdited) whereInput.value = result.todo.where || "";
      parsedTodoMeta = {
        frequency: result.todo.frequency || "One-time",
        tags: Array.isArray(result.todo.tags) ? result.todo.tags : [],
      };
      hasParsedTodo = true;
      setVoiceStatus(t("voice_todo_details_ready"));
    } catch (error) {
      console.error("Could not extract the spoken to-do details.", error);
      setVoiceStatus(t("voice_todo_parse_error"), "error");
    } finally {
      todoParseInFlight = false;
    }
  };

  const submitTranscript = async (rawText) => {
    const cleanText = (rawText || "").trim();
    if (!cleanText || (globalMode && (!voiceState.active || transcriptSubmitted || voiceState.requestInFlight))) return;
    if (globalMode) transcriptSubmitted = true;
    stopRec();
    if (globalMode) {
      voiceState.requestInFlight = true;
      voiceState.state = "processing";
      const requestController = new AbortController();
      voiceState.abortController = requestController;
      updateBottomNav();
      setVoiceStatus(t("voice_processing_state"));
      const letterContext = ["scan", "letter-result"].includes(appState.route) ? appState.scannedLetter : null;
      try {
        await askAssistant(cleanText, letterContext, {
          voiceAssistant: true,
          deferActions: true,
          keepRoute: true,
          pageContext,
          signal: requestController.signal,
          silent: true,
        });
      } finally {
        if (voiceState.abortController === requestController) {
          voiceState.requestInFlight = false;
          voiceState.abortController = null;
        }
      }
      return;
    }
    if (isTodo) {
      await parseTodoTranscript(cleanText);
    } else {
      closeModal();
      await askAssistant(cleanText);
    }
  };

  const recordVoiceBtn = document.getElementById("recordVoiceBtn");
  const voiceMicBtn = document.getElementById("voiceMicBtn");
  const stopRecordingMonitors = () => {
    if (recordingTimeout) {
      clearTimeout(recordingTimeout);
      recordingTimeout = null;
    }
    if (recordingCountdownTimer) {
      clearInterval(recordingCountdownTimer);
      recordingCountdownTimer = null;
    }
    if (vadInterval) {
      clearInterval(vadInterval);
      vadInterval = null;
    }
    if (audioCtx) {
      try { audioCtx.close(); } catch (_) {}
      audioCtx = null;
    }
    const wrap = document.getElementById("voiceRecordProgressWrap");
    if (wrap) wrap.classList.add("hidden");
  };
  const releaseMediaStream = () => {
    stopRecordingMonitors();
    if (mediaStream) {
      mediaStream.getTracks().forEach((track) => track.stop());
      mediaStream = null;
    }
  };
  const setRecordButton = (label, disabled = false) => {
    if (!recordVoiceBtn?.isConnected) return;
    recordVoiceBtn.textContent = label;
    recordVoiceBtn.disabled = disabled;
  };
  const microphoneErrorMessage = (error) => {
    switch (error?.name) {
      case "NotAllowedError":
      case "PermissionDeniedError":
        return t("voice_permission_denied");
      case "NotFoundError":
      case "DevicesNotFoundError":
        return t("voice_mic_not_found");
      case "NotReadableError":
      case "TrackStartError":
        return t("voice_mic_busy");
      case "SecurityError":
        return t("voice_mic_secure");
      case "NotSupportedError":
        return t("voice_record_unsupported");
      default:
        return t("voice_mic_error");
    }
  };
  const requestMicrophoneStream = async () => {
    if (!secureMicContext) {
      throw new DOMException("Microphone access requires a secure context.", "SecurityError");
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new DOMException("Microphone capture is not supported.", "NotSupportedError");
    }
    const policy = document.permissionsPolicy || document.featurePolicy;
    if (policy?.allowsFeature && !policy.allowsFeature("microphone")) {
      throw new DOMException("This page is not allowed to use the microphone.", "SecurityError");
    }
    if (navigator.permissions?.query) {
      try {
        const permission = await navigator.permissions.query({ name: "microphone" });
        if (permission.state === "denied") {
          throw new DOMException("Microphone access is blocked by browser settings.", "NotAllowedError");
        }
      } catch (error) {
        if (error?.name === "NotAllowedError") throw error;
      }
    }
    if (cancelRecordingStart) {
      throw new DOMException("The recording gesture ended before permission was requested.", "AbortError");
    }
    return navigator.mediaDevices.getUserMedia({ audio: true });
  };
  const stopCloudRecording = (shouldTranscribe) => {
    transcribeOnStop = shouldTranscribe;
    if (!shouldTranscribe) cancelRecordingStart = true;
    stopRecordingMonitors();
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
      if (shouldTranscribe) {
        setRecordButton(t("voice_transcribing"), true);
        if (globalMode) {
          setVoiceStatus(t("voice_processing_state"), "processing");
        } else setVoiceStatus(t("voice_transcribing"), "processing");
      }
      mediaRecorder.stop();
    } else {
      releaseMediaStream();
    }
  };
  const sendRecordingForTranscription = async (blob, mimeType, autoSubmit = false) => {
    const formData = new FormData();
    const extension = mimeType.includes("mp4")
      ? "mp4"
      : mimeType.includes("aac")
        ? "aac"
        : mimeType.includes("ogg")
          ? "ogg"
          : mimeType.includes("wav")
            ? "wav"
            : mimeType.includes("mpeg") || mimeType.includes("mp3")
              ? "mp3"
              : "webm";
    formData.append("audio", blob, `voice-recording.${extension}`);
    formData.append("language", "auto");
    formData.append("ui_language", appState.data.language || "en");

    transcriptionAbortController = new AbortController();
    const requestController = transcriptionAbortController;
    try {
      const response = await fetch("/api/transcribe-voice", {
        method: "POST",
        body: formData,
        signal: requestController.signal,
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) {
        console.error(`Voice transcription failed with HTTP ${response.status}:`, result.error || "");
        if (response.status === 503 && SpeechRec) {
          startSpeechRecognitionWithPermission();
          return;
        }
        if (response.status === 422) {
          setVoiceError(t("voice_no_speech"));
          return;
        }
        setVoiceError(
          response.status === 503
            ? t("voice_transcription_unavailable")
            : t("voice_transcription_failed")
        );
        return;
      }

      const transcriptText = (result.text || "").trim();
      const input = document.getElementById("voiceInputBox");
      if (input && !isTodo) input.value = transcriptText;
      if (autoSubmit && transcriptText) {
        await submitTranscript(transcriptText);
        return;
      }
      if (transcriptText && isTodo) await parseTodoTranscript(transcriptText);
      else setVoiceStatus(transcriptText ? t("voice_transcript_ready") : t("voice_no_speech"));
    } catch (error) {
      if (requestController.signal.aborted) return;
      console.error("Voice transcription request failed.", error);
      setVoiceError(t("voice_transcription_failed"));
    } finally {
      if (transcriptionAbortController === requestController) transcriptionAbortController = null;
      setRecordButton(t("voice_record_audio"));
    }
  };

  const startCloudRecording = async ({ autoSubmit = false } = {}) => {
    if (mediaRecorder && mediaRecorder.state === "recording") {
      stopCloudRecording(true);
      return;
    }
    if (recordingStarting) return;
    if (!canRecordAudio) {
      setVoiceError(t("voice_record_unsupported"));
      return;
    }

    stopRec();
    audioChunks = [];
    autoSubmitOnTranscript = autoSubmit;
    recordingStarting = true;
    cancelRecordingStart = false;
    if (recordVoiceBtn) recordVoiceBtn.disabled = true;
    setVoiceStatus(t("voice_requesting_mic"), "requesting");
    try {
      mediaStream = await requestMicrophoneStream();
      recordingStarting = false;
      if ((recordVoiceBtn && !recordVoiceBtn.isConnected) || cancelRecordingStart) {
        releaseMediaStream();
        if (holdToTalk && globalMode && voiceState.active) {
          closeGlobalVoiceAssistant();
          showToast(t("voice_hold_again"));
        }
        return;
      }

      const Recorder = window.MediaRecorder;
      const supportedTypes = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/ogg", "audio/mp4", "audio/aac"];
      const mimeType = supportedTypes.find(
        (type) => typeof Recorder.isTypeSupported === "function" && Recorder.isTypeSupported(type)
      );
      const recorder = new Recorder(mediaStream, mimeType ? { mimeType } : undefined);
      mediaRecorder = recorder;
      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) audioChunks.push(event.data);
      };
      let recordingTimersStarted = false;
      const beginRecordingTimers = () => {
        if (recordingTimersStarted) return;
        recordingTimersStarted = true;
        recordingStartedAt = Date.now();
        setRecordButton(t("voice_stop_audio"));
        setVoiceStatus(
          globalMode && holdToTalk ? t("voice_hold_release") : t("voice_countdown_left", { sec: 30 }),
          "listening"
        );
        const progressWrap = document.getElementById("voiceRecordProgressWrap");
        const progressBar = document.getElementById("voiceRecordProgressBar");
        const countdownEl = document.getElementById("voiceRecordCountdown");
        if (progressWrap) progressWrap.classList.remove("hidden");
        if (progressBar) progressBar.style.width = "100%";
        if (countdownEl) countdownEl.textContent = "30s";

        const maxMs = 30_000;
        if (recordingCountdownTimer) clearInterval(recordingCountdownTimer);
        recordingCountdownTimer = setInterval(() => {
          const barEl = document.getElementById("voiceRecordProgressBar");
          const secEl = document.getElementById("voiceRecordCountdown");
          if (!secEl && !barEl) {
            clearInterval(recordingCountdownTimer);
            recordingCountdownTimer = null;
            return;
          }
          const elapsed = Date.now() - recordingStartedAt;
          const remainingMs = Math.max(0, maxMs - elapsed);
          const remainingSec = Math.ceil(remainingMs / 1000);
          if (barEl) barEl.style.width = `${Math.max(0, (remainingMs / maxMs) * 100)}%`;
          if (secEl) secEl.textContent = `${remainingSec}s`;
          if (!holdToTalk && mediaRecorder && mediaRecorder.state === "recording") {
            setVoiceStatus(t("voice_countdown_left", { sec: remainingSec }));
          }
        }, 250);

        // Automatic end-of-speech silence detection (VAD) when tapping to talk
        if (!holdToTalk && mediaStream) {
          const AudioContextCtor = window.AudioContext || window.webkitAudioContext;
          if (AudioContextCtor) {
            try {
              audioCtx = new AudioContextCtor();
              if (typeof audioCtx.resume === "function") {
                audioCtx.resume().catch(() => {});
              }
              const source = audioCtx.createMediaStreamSource(mediaStream);
              const analyser = audioCtx.createAnalyser();
              analyser.fftSize = 1024;
              source.connect(analyser);
              const samples = new Float32Array(analyser.fftSize);
              let noiseFloor = 0.008;
              let speechFrames = 0;
              let hasSpoken = false;
              let lastSpeechAt = Date.now();
              const startedAt = Date.now();

              vadInterval = setInterval(() => {
                if (!mediaRecorder || mediaRecorder.state !== "recording") return;
                analyser.getFloatTimeDomainData(samples);
                let sum = 0;
                for (let i = 0; i < samples.length; i += 1) sum += samples[i] * samples[i];
                const rms = Math.sqrt(sum / samples.length);
                const now = Date.now();
                const elapsed = now - startedAt;
                if (elapsed < 350) {
                  noiseFloor = Math.min(0.025, Math.max(0.004, rms * 0.9));
                  return;
                }
                const speechThreshold = Math.max(0.016, noiseFloor * 2.3);
                if (rms >= speechThreshold) {
                  speechFrames += 1;
                  if (speechFrames >= 2) hasSpoken = true;
                  lastSpeechAt = now;
                } else {
                  speechFrames = 0;
                  noiseFloor = noiseFloor * 0.96 + rms * 0.04;
                }
                if (hasSpoken && now - lastSpeechAt >= 1350 && elapsed >= 700) {
                  stopCloudRecording(true);
                } else if (!hasSpoken && elapsed >= 8500) {
                  stopCloudRecording(true);
                }
              }, 100);
            } catch (_) {
              audioCtx = null;
            }
          }
        }
        recordingTimeout = setTimeout(() => stopCloudRecording(true), maxMs);
      };
      recorder.onstart = beginRecordingTimers;
      recorder.onstop = async () => {
        const shouldTranscribe = transcribeOnStop;
        const shouldAutoSubmit = autoSubmitOnTranscript;
        transcribeOnStop = false;
        autoSubmitOnTranscript = false;
        let recordedType = recorder.mimeType || audioChunks.find((chunk) => chunk.type)?.type || mimeType || "audio/webm";
        if (recordedType.startsWith("video/mp4")) {
          recordedType = "audio/mp4";
        }
        const recording = new Blob(audioChunks, { type: recordedType });
        const duration = recordingStartedAt ? Date.now() - recordingStartedAt : 0;
        recordingStartedAt = 0;
        audioChunks = [];
        mediaRecorder = null;
        releaseMediaStream();

        if (!shouldTranscribe) {
          setRecordButton(t("voice_record_audio"));
          return;
        }
        if (!recording.size || duration < 500) {
          setVoiceError(t("voice_record_too_short"));
          setRecordButton(t("voice_record_audio"));
          return;
        }
        await sendRecordingForTranscription(recording, recordedType, shouldAutoSubmit);
      };
      recorder.onerror = (event) => {
        console.error("Audio recording failed.", event.error || event);
        stopCloudRecording(false);
        setVoiceError(microphoneErrorMessage(event.error));
        setRecordButton(t("voice_record_audio"));
      };
      recorder.start(250);
      if (recorder.state === "recording") {
        beginRecordingTimers();
      }
      recordingStarting = false;
    } catch (error) {
      recordingStarting = false;
      if (error?.name === "AbortError" && cancelRecordingStart) {
        releaseMediaStream();
        finishHoldAfterPermission();
        return;
      }
      if (globalMode && !voiceState.active) return;
      console.error("Could not request microphone access or start audio recording.", error);
      releaseMediaStream();
      setRecordButton(t("voice_record_audio"));
      setVoiceError(microphoneErrorMessage(error));
    }
  };

  document.getElementById("cancelVoiceModal")?.addEventListener("click", () => {
    stopCloudRecording(false);
    stopRec();
    if (globalMode) closeGlobalVoiceAssistant();
    else closeModal();
  });

  document.getElementById("voiceFallbackForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    stopCloudRecording(false);
    stopRec();
    const text = document.getElementById("voiceInputBox").value.trim();
    if (!text) return;
    if (!isTodo) {
      closeModal();
      await askAssistant(text);
      return;
    }

    const submitButton = document.getElementById("voiceSubmitBtn");
    const rawDue = document.getElementById("todoDueInput")?.value.trim() || "";
    const rawWhere = document.getElementById("todoWhereInput")?.value.trim() || "";
    const due = rawDue || "Soon";
    const where = rawWhere || "To confirm";
    if (submitButton) submitButton.disabled = true;
    const shouldSmartParse = !hasParsedTodo || (!todoTitleEdited && !parsedTodoMeta);
    const created = await createTodo(
      text,
      due,
      where,
      parsedTodoMeta?.frequency || "One-time",
      parsedTodoMeta?.tags || [],
      shouldSmartParse
        ? { smartParse: true, dueCustomized: todoWhenEdited && Boolean(rawDue), whereCustomized: todoWhereEdited && Boolean(rawWhere) }
        : {}
    );
    if (created.ok) closeModal();
    else {
      if (submitButton) submitButton.disabled = false;
      setVoiceStatus(created.error || t("todo_add_error"), "error");
    }
  });

  const startSpeechRecognition = (overrideLang = null) => {
    if (!SpeechRec) {
      setVoiceError(t("voice_record_unsupported"));
      return;
    }
    stopRec();
    document.getElementById("voiceRecordProgressWrap")?.classList.add("hidden");
    intentionalStop = false;
    receivedFinalResult = false;
    latestTranscript = "";
    recognitionFailed = false;
    setVoiceStatus(t("voice_requesting_mic"), "requesting");
    try {
      recognition = new SpeechRec();
      const activeRecognition = recognition;
      const langMap = { en: "en-SG", zh: "zh-CN", ms: "ms-MY", ta: "ta-IN" };
      activeRecognition.lang = overrideLang || langMap[appState.data.language || "en"] || "en-SG";
      activeRecognition.interimResults = true;
      activeRecognition.continuous = Boolean(globalMode && holdToTalk);
      activeRecognition.onstart = () => {
        setRecordButton(t("voice_stop_audio"));
        setVoiceStatus(globalMode && holdToTalk ? t("voice_hold_release") : t("voice_recording"), "listening");
        voiceMicBtn?.setAttribute("aria-pressed", "true");
      };
      activeRecognition.onresult = async (event) => {
        let finalText = "";
        let interimText = "";
        for (let i = 0; i < event.results.length; i += 1) {
          const res = event.results[i];
          const piece = res[0]?.transcript || "";
          if (res.isFinal) finalText += `${piece} `;
          else interimText += `${piece} `;
        }
        latestTranscript = `${finalText}${interimText}`.replace(/\s+/g, " ").trim();
        const input = document.getElementById("voiceInputBox");
        if (input && !globalMode && !todoTitleEdited) input.value = latestTranscript;
        if (event.results[event.results.length - 1].isFinal && latestTranscript && !globalMode) {
          receivedFinalResult = true;
          intentionalStop = true;
          try { activeRecognition.stop(); } catch (error) {
            console.error("Could not stop speech recognition after its final result.", error);
          }
          setRecordButton(t("voice_record_audio"));
          voiceMicBtn?.setAttribute("aria-pressed", "false");
          if (isTodo || !globalMode) await submitTranscript(latestTranscript);
          else setVoiceStatus(t("voice_transcript_ready"));
        }
      };
      activeRecognition.onerror = (event) => {
        if (intentionalStop || event.error === "aborted") return;
        console.error("Speech recognition failed.", event.error);
        if (event.error === "language-unavailable" && !retriedFallbackLang) {
          retriedFallbackLang = true;
          const fallbackMap = { en: "en-US", zh: "zh-CN", ms: "id-ID", ta: "en-SG" };
          const nextLang = fallbackMap[appState.data.language || "en"] || navigator.language || "en-US";
          if (nextLang !== activeRecognition.lang) {
            startSpeechRecognition(nextLang);
            return;
          }
        }
        recognitionFailed = true;
        const message = ["not-allowed", "service-not-allowed"].includes(event.error)
          ? t("voice_permission_denied")
          : event.error === "no-speech"
            ? t("voice_no_speech")
            : t("voice_mic_error");
        setVoiceError(message);
      };
      activeRecognition.onend = async () => {
        if (recognition === activeRecognition) recognition = null;
        setRecordButton(t("voice_record_audio"));
        voiceMicBtn?.setAttribute("aria-pressed", "false");
        if (globalMode) {
          globalStopRequested = false;
          if (latestTranscript) {
            await submitTranscript(latestTranscript);
          } else if (!recognitionFailed) {
            showGlobalVoiceError(t("voice_record_too_short"));
          }
          return;
        }
        if (receivedFinalResult) return;
        if (intentionalStop) {
          if (latestTranscript) {
            receivedFinalResult = true;
            if (isTodo) await submitTranscript(latestTranscript);
            else setVoiceStatus(t("voice_transcript_ready"));
          } else setVoiceError(t("voice_no_speech"));
          return;
        }
        if (latestTranscript) {
          receivedFinalResult = true;
          if (isTodo || !globalMode) await submitTranscript(latestTranscript);
          else setVoiceStatus(t("voice_transcript_ready"));
          return;
        }
        if (!recognitionFailed) setVoiceError(t("voice_no_speech"));
      };
      activeRecognition.start();
    } catch (error) {
      recognition = null;
      recognitionFailed = true;
      console.error("Could not start speech recognition.", error);
      setVoiceError(microphoneErrorMessage(error));
    }
  };

  const finishHoldAfterPermission = () => {
    if (!holdToTalk || !globalMode || !voiceState.active) return;
    closeGlobalVoiceAssistant();
    showToast(t("voice_hold_again"));
  };

  const startSpeechRecognitionWithPermission = async () => {
    if (!SpeechRec || recordingStarting || recognition) {
      if (!SpeechRec) setVoiceError(t("voice_record_unsupported"));
      return;
    }
    recordingStarting = true;
    cancelRecordingStart = false;
    setRecordButton(t("voice_requesting_mic"), true);
    setVoiceStatus(t("voice_requesting_mic"), "requesting");
    try {
      mediaStream = await requestMicrophoneStream();
      recordingStarting = false;
      if (cancelRecordingStart || (globalMode && !voiceState.active) || (recordVoiceBtn && !recordVoiceBtn.isConnected)) {
        releaseMediaStream();
        finishHoldAfterPermission();
        return;
      }
      releaseMediaStream();
      startSpeechRecognition();
    } catch (error) {
      recordingStarting = false;
      releaseMediaStream();
      setRecordButton(t("voice_record_audio"));
      if (error?.name === "AbortError" && cancelRecordingStart) {
        finishHoldAfterPermission();
        return;
      }
      if (globalMode && !voiceState.active) return;
      console.error("Could not request microphone permission for speech recognition.", error);
      setVoiceError(microphoneErrorMessage(error));
    }
  };

  const startVoiceInput = () => {
    stopSpeech();
    if (isTodo) {
      todoTitleEdited = false;
      todoWhenEdited = false;
      todoWhereEdited = false;
    }
    if (useAutoDetectMic || !SpeechRec) {
      startCloudRecording({ autoSubmit: globalMode || !isTodo });
    } else {
      startSpeechRecognitionWithPermission();
    }
  };

  const stopSpeechRecognition = () => {
    if (!recognition) return;
    if (globalMode) globalStopRequested = true;
    intentionalStop = true;
    try {
      recognition.stop();
    } catch (error) {
      console.error("Could not stop speech recognition.", error);
      if (globalMode) globalStopRequested = false;
      setVoiceError(t("voice_mic_error"));
    }
  };

  const stopGlobalInput = () => {
    if (!voiceState.active || voiceState.requestInFlight || voiceState.state === "error") return;
    if (mediaRecorder && mediaRecorder.state === "recording") {
      stopCloudRecording(true);
      return;
    }
    if (recordingStarting) {
      cancelRecordingStart = true;
      setVoiceStatus(t("voice_hold_again"), "requesting");
      return;
    }
    if (recognition) {
      stopSpeechRecognition();
      return;
    }
    if (latestTranscript) {
      submitTranscript(latestTranscript);
      return;
    }
    showGlobalVoiceError(t("voice_record_too_short"));
  };

  const stopVoiceInput = () => {
    if (recordingStarting) {
      cancelRecordingStart = true;
      setRecordButton(t("voice_record_audio"));
      setVoiceStatus(t("voice_speak_or_type"), "error");
    } else if (mediaRecorder && mediaRecorder.state === "recording") {
      stopCloudRecording(true);
    } else if (recognition) {
      stopSpeechRecognition();
    } else {
      startVoiceInput();
    }
  };

  if (globalMode) {
    voiceState.cancel = () => {
      cancelRecordingStart = true;
      transcriptionAbortController?.abort();
      stopCloudRecording(false);
      stopRec();
    };
    voiceState.toggle = () => {
      if (voiceState.state === "processing") return;
      if (voiceState.state === "answer" || voiceState.state === "confirmation") {
        openVoiceModal("ask");
        return;
      }
      if (recordingStarting || recognition || (mediaRecorder && mediaRecorder.state === "recording")) {
        stopGlobalInput();
      } else {
        startGlobalInput();
      }
    };
    voiceState.stop = stopGlobalInput;
  }

  voiceMicBtn?.addEventListener("click", stopVoiceInput);
  recordVoiceBtn?.addEventListener("click", stopVoiceInput);

  const startGlobalInput = () => {
    if (!voiceState.active || voiceState.requestInFlight) return;
    transcriptSubmitted = false;
    latestTranscript = "";
    if (useAutoDetectMic || !SpeechRec) startCloudRecording({ autoSubmit: true });
    else startSpeechRecognitionWithPermission();
  };

  if (globalMode) startGlobalInput();
  else startVoiceInput();
}

async function createTodo(title, due_date = "Soon", where = "To confirm", frequency = "One-time", tags = [], options = {}) {
  try {
    const payload = { title, due_date, where, frequency, tags };
    if (options.smartParse) {
      payload.smart_parse = true;
      payload.language = appState.data.language || "en";
      payload.due_customized = Boolean(options.dueCustomized);
      payload.where_customized = Boolean(options.whereCustomized);
    }
    const res = await fetch("/api/todos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (res.ok) {
      appState.data.todos = data.todos;
      showToast(t("todo_added_toast"));
      if (appState.route === "todos") render();
      return { ok: true, todo: data.todo };
    } else {
      showToast(data.error || t("todo_add_error"));
      return { ok: false, error: data.error || t("todo_add_error") };
    }
  } catch (_) {
    showToast(t("todo_network_error"));
    return { ok: false, error: t("todo_network_error") };
  }
}

async function scanSampleLetter(sampleId) {
  showToast(t("reading_letter"));
  try {
    const res = await fetch("/api/scan-letter", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sample_id: sampleId, language: appState.data.language }),
    });
    const data = await res.json();
    if (res.ok) {
      setScannedLetterOriginal(data);
      appState.scannedPhotoUrl = null;
      navigate("letter-result");
    }
  } catch (_) {
    showToast(t("scan_sample_err"));
  }
}

async function openCameraOrFilePicker(cameraInput) {
  if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
    let stream = null;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } },
        audio: false,
      });
    } catch (_) {
      stream = null;
    }

    if (stream) {
      const stopStream = () => {
        stream.getTracks().forEach((tr) => tr.stop());
      };
      openModal(`
        <h2 style="margin:0 0 8px;font-size:1.3125rem;">${escapeHtml(t("take_photo"))}</h2>
        <p class="card-sub" style="margin-bottom:10px;">${escapeHtml(t("camera_ready"))}</p>
        <div class="camera-video-box">
          <video id="liveCameraVideo" autoplay playsinline muted></video>
        </div>
        <button class="btn-primary" type="button" id="snapCameraBtn" style="margin-bottom:10px;">${escapeHtml(t("snap_photo"))}</button>
        <div class="btn-row-2">
          <button class="btn-sm-outline" type="button" id="fallbackFileBtn">${escapeHtml(t("upload_photo_file"))}</button>
          <button class="btn-sm-outline" type="button" id="cancelCameraBtn">${escapeHtml(t("cancel"))}</button>
        </div>
      `);
      const videoEl = document.getElementById("liveCameraVideo");
      videoEl.srcObject = stream;

      document.getElementById("cancelCameraBtn").addEventListener("click", () => {
        stopStream();
        closeModal();
      });
      document.getElementById("fallbackFileBtn").addEventListener("click", () => {
        stopStream();
        closeModal();
        if (cameraInput) cameraInput.click();
      });
      document.getElementById("snapCameraBtn").addEventListener("click", () => {
        const canvas = document.createElement("canvas");
        canvas.width = videoEl.videoWidth || 1280;
        canvas.height = videoEl.videoHeight || 960;
        canvas.getContext("2d").drawImage(videoEl, 0, 0, canvas.width, canvas.height);
        stopStream();
        closeModal();
        canvas.toBlob(
          (blob) => {
            if (blob) {
              const capturedFile = new File([blob], `camera-letter-${Date.now()}.jpg`, { type: "image/jpeg" });
              scanUploadedFile(capturedFile);
            }
          },
          "image/jpeg",
          0.92
        );
      });
      return;
    }
  }

  if (cameraInput) cameraInput.click();
}

async function scanUploadedFile(file) {
  if (!file) return;
  showToast(t("reading_your_letter"));
  if (appState.scannedPhotoUrl && appState.scannedPhotoUrl.startsWith("blob:")) {
    try { URL.revokeObjectURL(appState.scannedPhotoUrl); } catch (_) {}
  }
  const looksLikeImage =
    (file.type && file.type.startsWith("image/")) ||
    /\.(jpe?g|png|gif|webp|bmp|heic|heif)$/i.test(file.name || "");
  if (looksLikeImage) {
    appState.scannedPhotoUrl = URL.createObjectURL(file);
  } else {
    appState.scannedPhotoUrl = null;
  }
  const form = new FormData();
  form.append("file", file);
  form.append("language", appState.data.language || "en");
  try {
    const res = await fetch("/api/scan-letter", { method: "POST", body: form });
    const data = await res.json();
    if (res.ok) {
      setScannedLetterOriginal(data);
      if (Array.isArray(data.scanned_history)) {
        appState.data.scanned_history = data.scanned_history;
      }
      if (data.preview_data_url) {
        appState.scannedPhotoUrl = data.preview_data_url;
      }
      navigate("letter-result");
    } else {
      showToast(data.error || t("scan_upload_err"));
    }
  } catch (_) {
    showToast(t("upload_failed"));
  }
}

function openEditProfileModal() {
  const p = appState.data.profile;
  openModal(`
    <h2 style="margin:0 0 12px;font-size:1.375rem;">${escapeHtml(t("edit_profile_title"))}</h2>
    <form id="editProfileForm">
      <div class="form-field"><label>${escapeHtml(t("field_full_name"))}</label><input name="name" value="${escapeHtml(p.name)}" required /></div>
      <div class="form-field"><label>${escapeHtml(t("field_call_you"))}</label><input name="greeting_name" value="${escapeHtml(p.greeting_name)}" required /></div>
      <div class="meta-grid-2">
        <div class="form-field" style="margin:0;"><label>${escapeHtml(t("field_age"))}</label><input name="age" type="number" min="1" max="120" value="${escapeHtml(p.age)}" required /></div>
        <div class="form-field" style="margin:0;"><label>${escapeHtml(t("field_gender"))}</label>
          <select name="gender">
            <option value="Male" ${p.gender === "Male" ? "selected" : ""}>${escapeHtml(t("gender_male"))}</option>
            <option value="Female" ${p.gender === "Female" ? "selected" : ""}>${escapeHtml(t("gender_female"))}</option>
          </select>
        </div>
      </div>
      <div class="meta-grid-2">
        <div class="form-field" style="margin:0;"><label>${escapeHtml(t("field_marital"))}</label><input name="marital_status" value="${escapeHtml(p.marital_status)}" /></div>
        <div class="form-field" style="margin:0;"><label>${escapeHtml(t("field_occupation"))}</label><input name="occupation" value="${escapeHtml(p.occupation)}" /></div>
      </div>
      <div class="form-field"><label>${escapeHtml(t("field_home"))}</label><input name="home" value="${escapeHtml(p.home)}" /></div>
      <div class="form-field"><label>${escapeHtml(t("field_health"))}</label><input name="health" value="${escapeHtml((p.health || []).join(", "))}" /></div>
      <div class="btn-row-2" style="margin-top:14px;">
        <button class="btn-sm-outline" type="button" id="cancelProfileEdit">${escapeHtml(t("cancel"))}</button>
        <button class="btn-sm-solid" type="submit">${escapeHtml(t("save"))}</button>
      </div>
    </form>
  `);
  document.getElementById("cancelProfileEdit").addEventListener("click", closeModal);
  document.getElementById("editProfileForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const payload = {
      name: fd.get("name"),
      greeting_name: fd.get("greeting_name"),
      age: Number(fd.get("age")),
      gender: fd.get("gender"),
      marital_status: fd.get("marital_status"),
      occupation: fd.get("occupation"),
      home: fd.get("home"),
      health: String(fd.get("health") || "").split(",").map((s) => s.trim()).filter(Boolean),
    };
    const submitBtn = document.querySelector('#editProfileForm button[type="submit"]');
    if (submitBtn) submitBtn.disabled = true;
    try {
      const res = await fetch("/api/profile", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const errBody = await res.json().catch(() => ({}));
        console.error(`Profile update failed with HTTP ${res.status}:`, errBody.error || "");
        showToast(errBody.error || t("profile_update_error"));
        return;
      }
      const data = await res.json();
      appState.data.profile = data.profile;
      if (data.evaluated_benefits) {
        appState.data.evaluated_benefits = data.evaluated_benefits;
      }
      closeModal();
      render();
      showToast(t("profile_updated_toast"));
    } catch (error) {
      console.error("Profile update request failed.", error);
      showToast(t("profile_update_error"));
    } finally {
      if (submitBtn && submitBtn.isConnected) submitBtn.disabled = false;
    }
  });
}

function officialLinkHtml(link) {
  let url;
  try {
    url = new URL(String(link || ""));
  } catch (_) {
    return "";
  }
  const host = url.hostname.toLowerCase();
  const trusted = url.protocol === "https:" && (host.endsWith(".gov.sg") || host === "chas.sg" || host.endsWith(".chas.sg"));
  if (!trusted) return "";
  const shownHost = host.replace(/^www\./, "");
  return `
    <a class="btn-sm-outline official-link" style="display:block;text-align:center;text-decoration:none;margin-bottom:6px;" href="${escapeHtml(url.href)}" target="_blank" rel="noopener noreferrer">🔗 ${escapeHtml(t("official_site"))}</a>
    <p class="card-sub" style="text-align:center;margin:0 0 12px;font-size:0.8125rem;">✅ ${escapeHtml(t("official_site_note"))} · ${escapeHtml(shownHost)}</p>`;
}

function openBenefitHowToModal(b) {
  const steps = b.how_to_claim || [];
  const spoken = `${b.title}. ${b.amount || ""}. ${steps.join(" ")}`;
  const canRemind = b.suggested_todo && !benefitTodoExists(b);
  openModal(`
    <h2 style="margin:0 0 6px;font-size:1.375rem;" id="benefitHowTitle">${escapeHtml(b.title)}</h2>
    <div class="meta-grid-2" style="margin-bottom:10px;">
      <div><div class="meta-label">${escapeHtml(t("benefit_subsidy"))}</div><div class="meta-val">${escapeHtml(b.amount || "")}</div></div>
      <div><div class="meta-label">${escapeHtml(b.date_label || "")}</div><div class="meta-val">${escapeHtml(b.date_value || "")}</div></div>
    </div>
    <button class="btn-primary" style="margin-bottom:12px;" type="button" id="benefitHowSpeak">${escapeHtml(t("read_to_me"))}</button>
    <div class="section-label">${escapeHtml(t("how_to_claim"))}</div>
    <div class="step-list" style="margin-bottom:16px;">
      ${steps.map((st, i) => `<div class="step-item"><span class="step-num">${i + 1}</span><div>${escapeHtml(st)}</div></div>`).join("")}
    </div>
    ${officialLinkHtml(b.link)}
    <div class="btn-row-2" style="margin-bottom:10px;">
      ${canRemind ? `<button class="btn-sm-outline" type="button" id="benefitHowRemind">${escapeHtml(t("remind_me"))}</button>` : ""}
      ${b.hotline ? `<a class="btn-sm-outline" style="text-align:center;text-decoration:none;" href="tel:${escapeHtml(b.hotline.replace(/\s+/g, ""))}">${escapeHtml(t("call_prefix", { num: b.hotline }))}</a>` : ""}
    </div>
    <button class="text-action-center" type="button" id="closeBenefitModal">${escapeHtml(t("got_it"))}</button>
  `, "benefitHowTitle");
  const speakBtn = document.getElementById("benefitHowSpeak");
  speakBtn.addEventListener("click", () => speakText(spoken, speakBtn));
  document.getElementById("closeBenefitModal").addEventListener("click", closeModal);
  const remindBtn = document.getElementById("benefitHowRemind");
  if (remindBtn) remindBtn.addEventListener("click", () => openBenefitRemindModal(b));
}

function openBenefitRemindModal(b) {
  const st = b.suggested_todo;
  if (!st) return;
  if ("Notification" in window && Notification.permission === "default") {
    try { Notification.requestPermission(); } catch (_) {}
  }
  openModal(`
    <h2 style="margin:0 0 6px;font-size:1.375rem;" id="benefitRemindTitle">${escapeHtml(t("remind_modal_title"))}</h2>
    <p class="card-sub" style="margin-bottom:4px;">${escapeHtml(st.title)}</p>
    <p class="card-sub" style="margin-bottom:14px;">${escapeHtml(t("benefits_remind_note"))}</p>
    <div style="display:flex;flex-direction:column;gap:10px;">
      <button class="btn-primary" style="font-size:1.0625rem;padding:13px;" type="button" data-benefit-remind-choice="Tomorrow 9:00 AM" data-delay="0">${escapeHtml(t("remind_tomorrow"))}</button>
      ${st.due_date ? `<button class="btn-sm-outline" type="button" data-benefit-remind-choice="${escapeHtml(st.due_date)}" data-delay="0">${escapeHtml(t("remind_on_day", { date: st.due_date }))}</button>` : ""}
      <button class="btn-sm-outline" type="button" data-benefit-remind-choice="Now (Demo)" data-delay="400">${escapeHtml(t("remind_now"))}</button>
      <button class="text-action-center" style="margin-top:4px;" type="button" id="cancelBenefitRemind">${escapeHtml(t("cancel"))}</button>
    </div>
  `, "benefitRemindTitle");
  document.getElementById("cancelBenefitRemind").addEventListener("click", closeModal);
  document.querySelectorAll("[data-benefit-remind-choice]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const label = btn.getAttribute("data-benefit-remind-choice");
      const delay = Number(btn.getAttribute("data-delay") || "0");
      btn.disabled = true;
      try {
        const addRes = await fetch("/api/todos", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            title: st.title,
            due_date: st.due_date || "Soon",
            where: st.where || "To confirm",
            frequency: "One-time",
            tags: [String(b.category || "benefit").toUpperCase()],
          }),
        });
        const added = await addRes.json();
        if (!addRes.ok) throw new Error(added.error || "add failed");
        await ensurePushSubscription();
        const remRes = await fetch(`/api/todos/${encodeURIComponent(added.todo.id)}/remind`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ remind_at: label, remind_at_ts: computeRemindAtTs(label, delay) }),
        });
        const reminded = remRes.ok ? await remRes.json() : added;
        appState.data.todos = reminded.todos;
        closeModal();
        render();
        showToast(t("benefits_reminder_toast"));
        if (delay > 0 && reminded.todo) sendTodoNotification(reminded.todo, delay);
      } catch (_) {
        btn.disabled = false;
        showToast(t("todo_add_error"));
      }
    });
  });
}

function openBenefitCardModal(b) {
  const { profile } = appState.data;
  openModal(`
    <h2 style="margin:0 0 12px;font-size:1.375rem;" id="benefitCardTitle">${escapeHtml(t("card_show_title"))}</h2>
    <div class="benefit-show-card">
      <div class="benefit-show-card-kind">${escapeHtml(b.subtitle || "")}</div>
      <div class="benefit-show-card-title">${escapeHtml(b.title)}</div>
      <div class="benefit-show-card-name">${escapeHtml((profile && profile.name) || "")}</div>
      <div class="benefit-show-card-valid">${escapeHtml(b.date_label || "")} ${escapeHtml(b.date_value || "")}</div>
    </div>
    <p class="card-sub" style="margin:12px 0 4px;">${escapeHtml(b.amount || "")}</p>
    <p class="card-sub" style="margin-bottom:14px;">${escapeHtml(t("card_show_note"))}</p>
    ${officialLinkHtml(b.link)}
    <button class="btn-primary" type="button" id="closeBenefitCard">${escapeHtml(t("got_it"))}</button>
  `, "benefitCardTitle");
  document.getElementById("closeBenefitCard").addEventListener("click", closeModal);
}

function bindDynamicHandlers() {
  document.querySelectorAll("[data-nav]").forEach((el) => {
    el.addEventListener("click", () => navigate(el.getAttribute("data-nav")));
  });

  const textSizeSettingsBtn = document.getElementById("textSizeSettingsBtn");
  if (textSizeSettingsBtn) {
    textSizeSettingsBtn.addEventListener("click", () => openTextSizeSettings(textSizeSettingsBtn));
  }

  document.querySelectorAll("[data-back]").forEach((el) => {
    el.addEventListener("click", () => goBack(el.getAttribute("data-back")));
  });

  document.querySelectorAll("[data-speak]").forEach((el) => {
    el.addEventListener("click", () => speakText(el.getAttribute("data-speak"), el));
  });

  document.querySelectorAll("[data-quick-ask]").forEach((el) => {
    el.addEventListener("click", () => askAssistant(el.getAttribute("data-quick-ask")));
  });

  const langSelect = document.getElementById("langSelect");
  if (langSelect) {
    langSelect.addEventListener("change", () => applyLanguageChange(langSelect.value));
  }

  document.querySelectorAll("[data-todo-filter]").forEach((el) => {
    el.addEventListener("click", () => {
      appState.todoFilter = el.getAttribute("data-todo-filter") || "all";
      render();
    });
  });

  const tapSpeakBtn = document.getElementById("tapSpeakBtn");
  if (tapSpeakBtn) tapSpeakBtn.addEventListener("click", () => openVoiceModal("ask"));

  const askTextForm = document.getElementById("askTextForm");
  if (askTextForm) {
    askTextForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const val = document.getElementById("askTextInput").value.trim();
      if (val) await askAssistant(val);
    });
  }

  // Singpass Login / Logout & PWA Install
  const openSingpassBtn = document.getElementById("openSingpassBtn");
  if (openSingpassBtn) {
    openSingpassBtn.addEventListener("click", () => {
      const authCfg = appState.data.auth_config || {};
      if (authCfg.oidc_configured && authCfg.demo_mode === false) {
        window.location.href = "/api/auth/singpass/login";
        return;
      }
      openModal(`
        <div style="text-align:center;">
          <div style="display:inline-block;background:#cf0b24;color:#fff;font-weight:900;padding:4px 14px;border-radius:10px;font-size:0.9375rem;margin-bottom:10px;">singpass MyInfo</div>
          <h2 style="margin:0 0 6px;font-size:1.375rem;">${escapeHtml(t("singpass_modal_title"))}</h2>
          <p class="card-sub" style="margin-bottom:14px;">${escapeHtml(t("singpass_modal_sub"))}</p>
          ${
            authCfg.oidc_configured
              ? `<button class="btn-singpass" style="margin-bottom:12px;" type="button" id="realSingpassOidcBtn"><span class="singpass-badge">singpass</span><span>Singpass / MyInfo Login</span></button>`
              : ""
          }
          <button class="persona-card" type="button" data-singpass-persona="teo">
            <div class="avatar-circle" style="width:48px;height:48px;font-size:1.125rem;">TE</div>
            <div>
              <div style="font-weight:800;font-size:1.0625rem;">Teo En Ming (${escapeHtml(trData("Uncle Teo"))})</div>
              <div class="card-sub">${escapeHtml(t("persona_teo_sub"))}</div>
            </div>
          </button>
          <button class="persona-card" type="button" data-singpass-persona="tan">
            <div class="avatar-circle" style="width:48px;height:48px;font-size:1.125rem;">TM</div>
            <div>
              <div style="font-weight:800;font-size:1.0625rem;">Tan Mei Ling (${escapeHtml(trData("Auntie Mei Ling"))})</div>
              <div class="card-sub">${escapeHtml(t("persona_tan_sub"))}</div>
            </div>
          </button>
          <button class="btn-sm-outline" style="width:100%;margin-top:6px;" type="button" id="cancelSingpassModal">${escapeHtml(t("cancel"))}</button>
        </div>
      `);
      const oidcBtn = document.getElementById("realSingpassOidcBtn");
      if (oidcBtn) {
        oidcBtn.addEventListener("click", () => {
          window.location.href = "/api/auth/singpass/login";
        });
      }
      document.getElementById("cancelSingpassModal").addEventListener("click", closeModal);
      document.querySelectorAll("[data-singpass-persona]").forEach((pBtn) => {
        pBtn.addEventListener("click", async () => {
          const personaId = pBtn.getAttribute("data-singpass-persona");
          showToast(t("syncing_singpass"));
          pBtn.disabled = true;
          try {
            const res = await fetch("/api/auth/singpass", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ persona_id: personaId }),
            });
            if (!res.ok) {
              console.error(`Singpass MyInfo sync failed with HTTP ${res.status}.`);
              showToast(t("singpass_sync_error"));
              return;
            }
            appState.data = await res.json();
            if (appState.data.sample_letters) appState.samples = appState.data.sample_letters;
            saveLoginState(true);
            closeModal();
            navigate("home", false);
            showToast(t("welcome_toast", { name: trData(appState.data.profile.greeting_name) }));
          } catch (error) {
            console.error("Singpass MyInfo sync request failed.", error);
            showToast(t("singpass_sync_error"));
          } finally {
            pBtn.disabled = false;
          }
        });
      });
    });
  }

  const singpassLogoutBtn = document.getElementById("singpassLogoutBtn");
  if (singpassLogoutBtn) {
    singpassLogoutBtn.addEventListener("click", async () => {
      singpassLogoutBtn.disabled = true;
      try {
        const res = await fetch("/api/auth/logout", { method: "POST" });
        if (!res.ok) {
          const errBody = await res.json().catch(() => ({}));
          console.error(`Singpass logout failed with HTTP ${res.status}:`, errBody.error || "");
          showToast(errBody.error || t("logout_error_toast"));
          return;
        }
        appState.data = await res.json();
        appState.history = [];
        saveLoginState(false);
        navigate("login", false);
        showToast(t("signed_out_toast"));
      } catch (error) {
        console.error("Singpass logout request failed.", error);
        showToast(t("logout_error_toast"));
      } finally {
        if (singpassLogoutBtn.isConnected) singpassLogoutBtn.disabled = false;
      }
    });
  }

  const installPwaBtn = document.getElementById("installPwaBtn");
  if (installPwaBtn && appState.deferredInstallPrompt) {
    installPwaBtn.addEventListener("click", async () => {
      appState.deferredInstallPrompt.prompt();
      await appState.deferredInstallPrompt.userChoice;
      appState.deferredInstallPrompt = null;
      render();
    });
  }

  // To-Do actions (with notification support)
  document.querySelectorAll("[data-remind-id]").forEach((el) => {
    el.addEventListener("click", async () => {
      const id = el.getAttribute("data-remind-id");
      const current = (appState.data.todos || []).find((x) => x.id === id);
      if (current && current.reminded) {
        const res = await fetch(`/api/todos/${encodeURIComponent(id)}/remind`, { method: "POST" });
        if (res.ok) {
          const data = await res.json();
          appState.data.todos = data.todos;
          render();
          showToast(t("reminder_off_toast"));
        }
        return;
      }

      if ("Notification" in window && Notification.permission === "default") {
        try { await Notification.requestPermission(); } catch (_) {}
      }

      openModal(`
        <h2 style="margin:0 0 6px;font-size:1.375rem;">${escapeHtml(t("remind_modal_title"))}</h2>
        <p class="card-sub" style="margin-bottom:14px;">${escapeHtml(trData((current && current.title) || "Reminder"))}</p>
        <div style="display:flex;flex-direction:column;gap:10px;">
          <button class="btn-primary" style="font-size:1.0625rem;padding:13px;" type="button" data-remind-choice="Now (Demo)" data-delay="400">${escapeHtml(t("remind_now"))}</button>
          <button class="btn-sm-outline" type="button" data-remind-choice="In 10 seconds" data-delay="10000">${escapeHtml(t("remind_10s"))}</button>
          <button class="btn-sm-outline" type="button" data-remind-choice="Tomorrow 9:00 AM" data-delay="0">${escapeHtml(t("remind_tomorrow"))}</button>
          <button class="text-action-center" style="margin-top:4px;" type="button" id="cancelRemindModal">${escapeHtml(t("cancel"))}</button>
        </div>
      `);
      document.getElementById("cancelRemindModal").addEventListener("click", closeModal);
      document.querySelectorAll("[data-remind-choice]").forEach((cBtn) => {
        cBtn.addEventListener("click", async () => {
          const label = cBtn.getAttribute("data-remind-choice");
          const delay = Number(cBtn.getAttribute("data-delay") || "0");
          cBtn.disabled = true;
          await ensurePushSubscription();
          const res = await fetch(`/api/todos/${encodeURIComponent(id)}/remind`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ remind_at: label, remind_at_ts: computeRemindAtTs(label, delay) }),
          });
          if (res.ok) {
            const data = await res.json();
            appState.data.todos = data.todos;
            closeModal();
            render();
            showToast(t("notification_set_toast", { label: trData(label) }));
            if (delay > 0) {
              sendTodoNotification(data.todo, delay);
            }
          } else {
            cBtn.disabled = false;
          }
        });
      });
    });
  });

  document.querySelectorAll("[data-done-id]").forEach((el) => {
    el.addEventListener("click", async () => {
      const id = el.getAttribute("data-done-id");
      const res = await fetch(`/api/todos/${encodeURIComponent(id)}/done`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        appState.data.todos = data.todos;
        render();
        if (data.todo.done && data.next_todo && data.next_todo.hidden && data.next_todo.show_from_label) {
          showToast(t("next_recurring_hidden_toast", {
            date: trData(data.next_todo.due_date),
            show: trData(data.next_todo.show_from_label),
          }), 6000);
        } else if (data.todo.done && data.next_todo) {
          showToast(t("next_recurring_toast", { date: trData(data.next_todo.due_date) }));
        } else {
          showToast(data.todo.done ? t("marked_done_toast") : t("moved_back_toast"));
        }
      }
    });
  });

  document.querySelectorAll("[data-delete-todo-id]").forEach((el) => {
    el.addEventListener("click", () => {
      const id = el.getAttribute("data-delete-todo-id");
      const current = (appState.data.todos || []).find((x) => x.id === id);
      const taskTitle = trData((current && current.title) || t("delete_todo"));
      openModal(`
        <h2 style="margin:0 0 8px;font-size:1.375rem;" id="deleteTodoConfirmTitle">${escapeHtml(t("delete_todo_confirm_title"))}</h2>
        <p class="card-sub" style="margin-bottom:16px;font-size:1rem;" id="deleteTodoConfirmDesc">${escapeHtml(t("delete_todo_confirm_sub", { title: taskTitle }))}</p>
        <div class="btn-row-2">
          <button class="btn-sm-outline" type="button" id="cancelDeleteTodoBtn">${escapeHtml(t("cancel"))}</button>
          <button class="btn-sm-solid" style="background:var(--red-singpass);border-color:var(--red-singpass);" type="button" id="confirmDeleteTodoBtn">${escapeHtml(t("delete_todo_confirm_btn"))}</button>
        </div>
      `, "deleteTodoConfirmTitle", "deleteTodoConfirmDesc");
      document.getElementById("cancelDeleteTodoBtn").addEventListener("click", closeModal);
      const confirmBtn = document.getElementById("confirmDeleteTodoBtn");
      confirmBtn.addEventListener("click", async () => {
        confirmBtn.disabled = true;
        try {
          const res = await fetch(`/api/todos/${encodeURIComponent(id)}`, { method: "DELETE" });
          if (res.ok) {
            const data = await res.json();
            appState.data.todos = data.todos;
            closeModal();
            render();
            showToast(t("deleted_todo_toast"));
          } else if (res.status === 404) {
            appState.data.todos = (appState.data.todos || []).filter((x) => x.id !== id);
            closeModal();
            render();
            showToast(t("deleted_todo_toast"));
          } else {
            confirmBtn.disabled = false;
            showToast(t("delete_todo_error"));
          }
        } catch (_) {
          confirmBtn.disabled = false;
          showToast(t("delete_todo_error"));
        }
      });
    });
  });

  const addTodoBtn = document.getElementById("addTodoBtn");
  if (addTodoBtn) addTodoBtn.addEventListener("click", () => openVoiceModal("todo"));

  // My Benefits: how to claim, remind me, clinic cards, auto-paid list
  const benefitsAutoToggle = document.getElementById("benefitsAutoToggle");
  if (benefitsAutoToggle) {
    benefitsAutoToggle.addEventListener("click", () => {
      appState.benefitsAutoOpen = !appState.benefitsAutoOpen;
      if (!appState.benefitsAutoOpen) appState.benefitTab = "all";
      render();
    });
  }

  document.querySelectorAll("[data-benefit-tab]").forEach((el) => {
    el.addEventListener("click", () => {
      appState.benefitTab = el.getAttribute("data-benefit-tab");
      render();
    });
  });

  document.querySelectorAll("[data-claim-benefit]").forEach((el) => {
    el.addEventListener("click", () => {
      const b = benefitItems().find((x) => x.id === el.getAttribute("data-claim-benefit"));
      if (b) openBenefitHowToModal(b);
    });
  });

  document.querySelectorAll("[data-benefit-remind]").forEach((el) => {
    el.addEventListener("click", () => {
      const b = benefitItems().find((x) => x.id === el.getAttribute("data-benefit-remind"));
      if (b) openBenefitRemindModal(b);
    });
  });

  document.querySelectorAll("[data-benefit-card]").forEach((el) => {
    el.addEventListener("click", () => {
      const b = benefitItems().find((x) => x.id === el.getAttribute("data-benefit-card"));
      if (b) openBenefitCardModal(b);
    });
  });

  // Profile Edit
  const editProfileBtn = document.getElementById("editProfileBtn");
  if (editProfileBtn) editProfileBtn.addEventListener("click", openEditProfileModal);

  // Scan Letter
  const vfCameraBtn = document.getElementById("vfCameraBtn");
  const takePhotoBtn = document.getElementById("takePhotoBtn");
  const choosePhotoBtn = document.getElementById("choosePhotoBtn");
  const cameraInput = document.getElementById("cameraFileInput");
  const galleryInput = document.getElementById("galleryFileInput");

  if (vfCameraBtn && cameraInput) {
    vfCameraBtn.addEventListener("click", () => openCameraOrFilePicker(cameraInput));
  }
  if (takePhotoBtn && cameraInput) {
    takePhotoBtn.addEventListener("click", () => openCameraOrFilePicker(cameraInput));
    cameraInput.addEventListener("change", () => {
      const f = cameraInput.files && cameraInput.files[0];
      cameraInput.value = "";
      if (f) scanUploadedFile(f);
    });
  }
  if (choosePhotoBtn && galleryInput) {
    choosePhotoBtn.addEventListener("click", () => galleryInput.click());
    galleryInput.addEventListener("change", () => {
      const f = galleryInput.files && galleryInput.files[0];
      galleryInput.value = "";
      if (f) scanUploadedFile(f);
    });
  }

  document.querySelectorAll("[data-open-scan-id]").forEach((el) => {
    el.addEventListener("click", async () => {
      const scanId = el.getAttribute("data-open-scan-id");
      const rec = (appState.data.scanned_history || []).find((x) => x.id === scanId);
      if (!rec) return;
      const targetLang = appState.data.language || "en";
      // The server translates from its stored original of this scan (looked up by id).
      setScannedLetterOriginal(rec, { cacheAsOriginal: false });
      appState.scannedPhotoUrl = rec.preview_data_url || null;
      const pending = translateScannedLetter(targetLang);
      navigate("letter-result");
      await pending;
      appState.scannedPhotoUrl = (appState.scannedLetter && appState.scannedLetter.preview_data_url) || rec.preview_data_url || null;
      if (appState.route === "letter-result") render();
    });
  });

  document.querySelectorAll("[data-delete-scan-id]").forEach((el) => {
    el.addEventListener("click", async (e) => {
      e.stopPropagation();
      const scanId = el.getAttribute("data-delete-scan-id");
      if (!scanId) return;
      try {
        const res = await fetch(`/api/scan-history/${encodeURIComponent(scanId)}`, { method: "DELETE" });
        if (res.ok) {
          const data = await res.json();
          appState.data.scanned_history = data.scanned_history || [];
          render();
          showToast(t("scan_history_deleted"));
        } else if (res.status === 404) {
          appState.data.scanned_history = (appState.data.scanned_history || []).filter((x) => x.id !== scanId);
          render();
        }
      } catch (_) {}
    });
  });

  // Letter Result actions
  const addLetterTodoBtn = document.getElementById("addLetterTodoBtn");
  if (addLetterTodoBtn && appState.scannedLetter) {
    addLetterTodoBtn.addEventListener("click", async () => {
      const st = appState.scannedLetter.suggested_todo || {};
      const looksLikeRawFilename = (val) => /\.(?:jpe?g|png|webp|gif|bmp|heic|heif|pdf)\b/i.test(String(val || ""));
      const cleanTitle = st.title && !looksLikeRawFilename(st.title)
        ? st.title
        : t("review_scanned_letter");
      const cleanWhere = st.where && !looksLikeRawFilename(st.where)
        ? st.where
        : (!looksLikeRawFilename(appState.scannedLetter.sender) ? appState.scannedLetter.sender : "Check letter contact");
      await createTodo(
        cleanTitle,
        st.due_date || appState.scannedLetter.dated || "Soon",
        cleanWhere || "Check letter contact",
        st.frequency || "One-time",
        st.tags || []
      );
      navigate("todos");
    });
  }

  const askLetterBtn = document.getElementById("askLetterBtn");
  if (askLetterBtn && appState.scannedLetter) {
    askLetterBtn.addEventListener("click", () => {
      askAssistant(t("ask_about_letter_query"), appState.scannedLetter);
    });
  }

  const openPhotoPreviewModal = () => {
    const photoSrc = (appState.scannedLetter && appState.scannedLetter.preview_data_url) || appState.scannedPhotoUrl;
    const previewBody = photoSrc
      ? `<img class="letter-photo-preview" src="${escapeHtml(photoSrc)}" alt="${escapeHtml(t("photo_of_letter"))}" />`
      : `<div class="letter-text-preview">${escapeHtml(appState.scannedLetter.preview_text || t("no_preview"))}</div>`;
    openModal(`
      <h2 style="margin:0 0 12px;font-size:1.3125rem;">${escapeHtml(t("photo_of_letter"))}</h2>
      ${previewBody}
      <button class="btn-primary" style="margin-top:14px;" type="button" id="closeLetterPhotoBtn">${escapeHtml(t("close"))}</button>
    `);
    document.getElementById("closeLetterPhotoBtn").addEventListener("click", closeModal);
  };

  const retryLetterTranslateBtn = document.getElementById("retryLetterTranslateBtn");
  if (retryLetterTranslateBtn) {
    retryLetterTranslateBtn.addEventListener("click", async () => {
      retryLetterTranslateBtn.disabled = true;
      const pending = translateScannedLetter(appState.data.language || "en");
      render();
      await pending;
      render();
    });
  }

  const thumbPreviewBtn = document.getElementById("thumbPreviewBtn");
  if (thumbPreviewBtn && appState.scannedLetter) {
    thumbPreviewBtn.addEventListener("click", openPhotoPreviewModal);
  }

  const seeLetterPhotoBtn = document.getElementById("seeLetterPhotoBtn");
  if (seeLetterPhotoBtn && appState.scannedLetter) {
    seeLetterPhotoBtn.addEventListener("click", openPhotoPreviewModal);
  }

  // Hotlines call sheet
  document.querySelectorAll("[data-call-num]").forEach((el) => {
    el.addEventListener("click", () => {
      const name = el.getAttribute("data-call-name");
      const num = el.getAttribute("data-call-num");
      const telHref = `tel:${num.replace(/\s+/g, "")}`;
      openModal(`
        <h2 style="margin:0 0 6px;font-size:1.375rem;">${escapeHtml(t("call_confirm_prefix", { name }))}</h2>
        <div style="font-size:1.875rem;font-weight:900;color:var(--green);margin:8px 0 16px;">${escapeHtml(num)}</div>
        <div class="btn-row-2">
          <button class="btn-sm-outline" type="button" id="cancelCallModal">${escapeHtml(t("cancel"))}</button>
          <a class="btn-sm-solid" style="text-decoration:none;text-align:center;" href="${escapeHtml(telHref)}">${escapeHtml(t("call_now"))}</a>
        </div>
      `);
      document.getElementById("cancelCallModal").addEventListener("click", closeModal);
    });
  });
}

// Persistent Bottom Nav & Backdrop Click
document.querySelectorAll(".bottom-nav .nav-tab:not(.nav-mic-tab)").forEach((btn) => {
  btn.addEventListener("click", () => navigate(btn.getAttribute("data-route")));
});
const navMic = document.getElementById("navMic");
let navMicGesture = null;
let suppressNavMicClick = false;
let suppressNavMicClickTimer = null;

const suppressNextNavMicClick = () => {
  suppressNavMicClick = true;
  clearTimeout(suppressNavMicClickTimer);
  suppressNavMicClickTimer = setTimeout(() => {
    suppressNavMicClick = false;
  }, 1000);
};

const clearNavMicClickSuppression = () => {
  suppressNavMicClick = false;
  clearTimeout(suppressNavMicClickTimer);
};

const cancelNavMicGesture = () => {
  if (!navMicGesture) return;
  clearTimeout(navMicGesture.timer);
  const wasLongPress = navMicGesture.longPressed;
  navMicGesture = null;
  navMic.classList.remove("is-holding");
  if (wasLongPress) {
    suppressNextNavMicClick();
    closeGlobalVoiceAssistant();
  }
};

navMic.addEventListener("pointerdown", (event) => {
  if (!event.isPrimary || event.button !== 0 || navMicGesture) return;
  clearNavMicClickSuppression();
  const gesture = { pointerId: event.pointerId, longPressed: false, timer: null };
  navMicGesture = gesture;
  navMic.classList.add("is-holding");
  try {
    navMic.setPointerCapture(event.pointerId);
  } catch (error) {
    if (error.name !== "NotFoundError") {
      console.error("Could not capture the microphone button pointer.", error);
    }
  }
  gesture.timer = setTimeout(() => {
    if (navMicGesture !== gesture) return;
    gesture.longPressed = true;
    dismissMicGestureHint();
    if (typeof navigator.vibrate === "function") {
      try {
        navigator.vibrate(18);
      } catch (error) {
        console.error("Microphone haptic feedback is unavailable.", error);
      }
    }
    toggleGlobalVoiceAssistant(true, { holdToTalk: true });
  }, 500);
});

navMic.addEventListener("pointerup", (event) => {
  if (!navMicGesture || navMicGesture.pointerId !== event.pointerId) return;
  const gesture = navMicGesture;
  clearTimeout(gesture.timer);
  navMicGesture = null;
  navMic.classList.remove("is-holding");
  if (gesture.longPressed) {
    suppressNextNavMicClick();
    appState.voiceAssistant.stop?.();
  }
});

navMic.addEventListener("pointercancel", cancelNavMicGesture);
navMic.addEventListener("lostpointercapture", cancelNavMicGesture);
navMic.addEventListener("contextmenu", (event) => event.preventDefault());
navMic.addEventListener("click", (event) => {
  if (suppressNavMicClick && event.detail > 0) {
    event.preventDefault();
    clearNavMicClickSuppression();
    return;
  }
  clearNavMicClickSuppression();
  if (appState.voiceAssistant.active) closeGlobalVoiceAssistant();
  navigate("home");
});
document.getElementById("dismissMicGestureHint").addEventListener("click", dismissMicGestureHint);
window.addEventListener("blur", cancelNavMicGesture);

document.getElementById("modalBackdrop").addEventListener("click", (e) => {
  if (e.target.id === "modalBackdrop") closeModal();
});

document.addEventListener("keydown", (e) => {
  if (!textSizeSettingsTrigger) return;
  if (e.key === "Escape") {
    e.preventDefault();
    closeModal();
    return;
  }
  if (e.key === "Tab") {
    const focusable = [...document.querySelectorAll("#modalContent button, #modalContent input, #modalContent [tabindex]:not([tabindex='-1'])")]
      .filter((element) => !element.disabled);
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }
});

applyTextSizePreference(savedTextSizePreference());
registerPwa();
render();