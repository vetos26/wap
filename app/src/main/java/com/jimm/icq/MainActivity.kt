package com.jimm.icq

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.core.view.WindowCompat
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.ChatBubble
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Contacts
import androidx.compose.material.icons.filled.DoneAll
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.Headphones
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Send
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Videocam
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Divider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.UUID

// Classic Jimm palette: ICQ blue chrome, pale list background, compact monochrome text.
private val Ink = Color(0xFFE4EAF0)
private val Panel = Color(0xFF285B83)
private val PanelRaised = Color(0xFF3D78A5)
private val Lime = Color(0xFFD3ECFA)
private val Muted = Color(0xFF536A7C)
private val White = Color(0xFF14283A)
private val Bubble = Color(0xFFF2F6F9)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        window.statusBarColor = android.graphics.Color.rgb(16, 17, 20)
        window.navigationBarColor = android.graphics.Color.rgb(26, 28, 32)
        WindowCompat.getInsetsController(window, window.decorView).apply {
            isAppearanceLightStatusBars = false
            isAppearanceLightNavigationBars = false
        }
        setContent { IcqApp() }
    }
}

private data class ChatMessage(
    val id: String = UUID.randomUUID().toString(),
    val text: String,
    val mine: Boolean,
    val time: String = SimpleDateFormat("HH:mm", Locale.getDefault()).format(Date())
)

private data class Conversation(
    val id: String,
    val name: String,
    val handle: String,
    val online: Boolean,
    val color: Color,
    val preview: String,
    val time: String,
    val unread: Int = 0,
    val messages: List<ChatMessage> = emptyList()
)

private enum class MainTab(val title: String) {
    Chats("Чаты"), Contacts("Контакты"), Calls("Звонки"), Profile("Профиль")
}

@Composable
private fun IcqApp() {
    MaterialTheme(
        colorScheme = lightColorScheme(
            primary = Panel,
            onPrimary = Color.White,
            background = Ink,
            surface = Color.White,
            onSurface = White,
            secondary = PanelRaised
        ),
        typography = Typography(bodyLarge = TextStyle(fontFamily = FontFamily.Monospace))
    ) {
        var loading by remember { mutableStateOf(true) }
        LaunchedEffect(Unit) {
            delay(1450)
            loading = false
        }
        if (loading) LoadingScreen() else MessengerHome()
    }
}

@Composable
private fun LoadingScreen() {
    val transition = rememberInfiniteTransition(label = "loader")
    val pulse by transition.animateFloat(
        initialValue = 0.92f,
        targetValue = 1.06f,
        animationSpec = infiniteRepeatable(tween(900, easing = FastOutSlowInEasing), RepeatMode.Reverse),
        label = "pulse"
    )
    Box(Modifier.fillMaxSize().background(Panel), contentAlignment = Alignment.Center) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Box(
                Modifier.size(94.dp).scale(pulse).background(Lime, RoundedCornerShape(4.dp)),
                contentAlignment = Alignment.Center
            ) {
                Text("J", color = Panel, fontSize = 62.sp, fontWeight = FontWeight.Black, letterSpacing = (-4).sp)
            }
            Spacer(Modifier.height(22.dp))
            Text("Jimm", color = Color.White, fontSize = 27.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(5.dp))
            Text("ICQ mobile client", color = Color(0xFFD7EAF7), fontSize = 12.sp)
            Spacer(Modifier.height(24.dp))
            Text("Подключение к сети…", color = Color.White, fontSize = 12.sp)
            Spacer(Modifier.height(26.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                repeat(3) { index ->
                    val alpha = if (index == 1) 1f else .45f
                    Box(Modifier.size(7.dp).alpha(alpha).background(Lime, CircleShape))
                }
            }
        }
        Text("JAVA ME CLASSIC  ·  ANDROID EDITION", Modifier.align(Alignment.BottomCenter).padding(bottom = 34.dp), color = Color(0xFFD7EAF7), fontSize = 9.sp, letterSpacing = 1.sp)
    }
}

@Composable
private fun MessengerHome() {
    val context = LocalContext.current
    val chats = remember { mutableStateListOf<Conversation>().apply { addAll(loadConversations(context)) } }
    var selectedId by remember { mutableStateOf<String?>(null) }
    var tab by remember { mutableStateOf(MainTab.Chats) }
    var search by remember { mutableStateOf("") }
    var showNewChat by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    fun save() = saveConversations(context, chats)
    fun updateConversation(updated: Conversation) {
        val index = chats.indexOfFirst { it.id == updated.id }
        if (index >= 0) chats[index] = updated
        save()
    }
    fun openChat(id: String) {
        chats.firstOrNull { it.id == id }?.let { conversation ->
            if (conversation.unread > 0) updateConversation(conversation.copy(unread = 0))
        }
        selectedId = id
    }

    val selected = chats.firstOrNull { it.id == selectedId }
    if (selected != null) {
        ConversationScreen(
            conversation = selected,
            onBack = { selectedId = null },
            onSend = { text ->
                val nextMessages = selected.messages + ChatMessage(text = text, mine = true)
                updateConversation(selected.copy(messages = nextMessages, preview = text, time = "сейчас", unread = 0))
                scope.launch { delay(250) }
            }
        )
        return
    }

    Scaffold(
        containerColor = Ink,
        contentWindowInsets = WindowInsets(0, 0, 0, 0),
        bottomBar = {
            Row(Modifier.fillMaxWidth().background(Panel).navigationBarsPadding(), verticalAlignment = Alignment.CenterVertically) {
                MainTab.values().forEach { item ->
                    val icon = when (item) {
                        MainTab.Chats -> Icons.Default.ChatBubble
                        MainTab.Contacts -> Icons.Default.Contacts
                        MainTab.Calls -> Icons.Default.Call
                        MainTab.Profile -> Icons.Default.Person
                    }
                    val active = tab == item
                    Column(
                        Modifier.weight(1f).height(48.dp).clickable { tab = item }
                            .background(if (active) PanelRaised else Panel).padding(vertical = 4.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Icon(icon, contentDescription = item.title, tint = Color.White, modifier = Modifier.size(16.dp))
                        Text(item.title.uppercase(), color = if (active) Color.White else Color(0xFFD7EAF7), fontSize = 8.sp, letterSpacing = .2.sp)
                    }
                }
            }
        }
    ) { padding ->
        Column(Modifier.fillMaxSize().padding(padding).statusBarsPadding().background(Ink)) {
            when (tab) {
                MainTab.Chats -> ChatsPage(
                    chats = chats,
                    search = search,
                    onSearch = { search = it },
                    onChatClick = ::openChat,
                    onNewChat = { showNewChat = true }
                )
                MainTab.Contacts -> ContactsPage(chats, search, { search = it }, ::openChat)
                MainTab.Calls -> CallsPage(chats, ::openChat)
                MainTab.Profile -> ProfilePage()
            }
        }
    }

    if (showNewChat) {
        NewChatDialog(
            contacts = chats,
            onDismiss = { showNewChat = false },
            onSelect = { id -> showNewChat = false; openChat(id) }
        )
    }
}

@Composable
private fun ChatsPage(
    chats: List<Conversation>, search: String, onSearch: (String) -> Unit,
    onChatClick: (String) -> Unit, onNewChat: () -> Unit
) {
    Column(Modifier.fillMaxSize()) {
        Row(Modifier.fillMaxWidth().background(Panel).padding(start = 18.dp, end = 12.dp, top = 10.dp, bottom = 10.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Jimm", fontSize = 21.sp, fontWeight = FontWeight.Bold, color = Color.White)
                Text("Контакты  ·  ICQ online", fontSize = 10.sp, color = Color(0xFFD7EAF7))
            }
            IconButton(onClick = onNewChat, modifier = Modifier.size(38.dp).background(Lime, RoundedCornerShape(3.dp))) {
                Icon(Icons.Default.Add, contentDescription = "Новый чат", tint = Panel)
            }
        }
        SearchField(search, onSearch, "Поиск по чатам")
        Row(Modifier.padding(horizontal = 22.dp, vertical = 14.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("Сообщения", color = White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.width(9.dp))
            val unread = chats.sumOf { it.unread }
            if (unread > 0) Box(Modifier.background(PanelRaised, CircleShape).padding(horizontal = 8.dp, vertical = 3.dp)) {
                Text(unread.toString(), color = Lime, fontSize = 11.sp, fontWeight = FontWeight.Bold)
            }
            Spacer(Modifier.weight(1f))
            Text("Недавние", color = Muted, fontSize = 12.sp)
            Icon(Icons.Default.ExpandMore, contentDescription = null, tint = Muted, modifier = Modifier.size(18.dp))
        }
        val filtered = chats.filter { it.name.contains(search, true) || it.preview.contains(search, true) }
        if (filtered.isEmpty()) EmptyState("Ничего не найдено", "Попробуй изменить запрос")
        else LazyColumn(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            items(filtered, key = { it.id }) { conversation ->
                ChatRow(conversation) { onChatClick(conversation.id) }
            }
        }
    }
}

@Composable
private fun SearchField(value: String, onValue: (String) -> Unit, hint: String) {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 20.dp).height(48.dp)
            .background(Color.White, RoundedCornerShape(3.dp)).padding(horizontal = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(Icons.Default.Search, contentDescription = null, tint = Panel, modifier = Modifier.size(18.dp))
        Spacer(Modifier.width(10.dp))
        BasicTextField(
            value = value, onValueChange = onValue, singleLine = true,
            textStyle = TextStyle(color = White, fontSize = 14.sp),
            decorationBox = { inner ->
                Box {
                    if (value.isEmpty()) Text(hint, color = Muted, fontSize = 14.sp)
                    inner()
                }
            }, modifier = Modifier.fillMaxWidth()
        )
    }
}

@Composable
private fun ChatRow(conversation: Conversation, onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = 20.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Avatar(conversation.name, conversation.color, conversation.online, 54)
        Spacer(Modifier.width(14.dp))
        Column(Modifier.weight(1f)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(conversation.name, color = White, fontWeight = FontWeight.SemiBold, fontSize = 15.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false))
                if (conversation.online) {
                    Spacer(Modifier.width(6.dp))
                    Box(Modifier.size(6.dp).background(Lime, CircleShape))
                }
            }
            Spacer(Modifier.height(5.dp))
            Text(conversation.preview, color = Muted, fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        Spacer(Modifier.width(10.dp))
        Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(7.dp)) {
            Text(conversation.time, color = if (conversation.unread > 0) Lime else Muted, fontSize = 11.sp)
            if (conversation.unread > 0) Box(Modifier.background(Lime, CircleShape).padding(horizontal = 7.dp, vertical = 3.dp)) {
                Text(conversation.unread.toString(), color = Ink, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            }
        }
    }
}

@Composable
private fun Avatar(name: String, color: Color, online: Boolean, size: Int) {
    Box(Modifier.size(size.dp), contentAlignment = Alignment.BottomEnd) {
        Box(Modifier.size(size.dp).background(color, RoundedCornerShape(3.dp)), contentAlignment = Alignment.Center) {
            Text(name.split(" ").take(2).mapNotNull { it.firstOrNull() }.joinToString("").uppercase(), color = Color.White, fontSize = (size / 3.1f).sp, fontWeight = FontWeight.Bold)
        }
        if (online) Box(Modifier.size(12.dp).background(Color(0xFF2FA44F), RoundedCornerShape(1.dp)).padding(3.dp).background(Color.White, RoundedCornerShape(1.dp)).padding(2.dp).background(Color(0xFF2FA44F), RoundedCornerShape(1.dp)))
    }
}

@Composable
private fun ConversationScreen(conversation: Conversation, onBack: () -> Unit, onSend: (String) -> Unit) {
    var draft by remember(conversation.id) { mutableStateOf("") }
    var showCallNotice by remember { mutableStateOf(false) }
    val listState = rememberLazyListState()
    LaunchedEffect(conversation.messages.size) {
        if (conversation.messages.isNotEmpty()) listState.animateScrollToItem(conversation.messages.lastIndex)
    }
    Column(Modifier.fillMaxSize().background(Ink).statusBarsPadding()) {
        Row(Modifier.fillMaxWidth().height(62.dp).background(Panel).padding(horizontal = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, "Назад", tint = White) }
            Avatar(conversation.name, conversation.color, conversation.online, 40)
            Spacer(Modifier.width(11.dp))
            Column(Modifier.weight(1f)) {
                Text(conversation.name, color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                Text(if (conversation.online) "online" else "был(а) недавно", color = if (conversation.online) Color(0xFFD3ECFA) else Color(0xFFB8CAD8), fontSize = 10.sp)
            }
            IconButton(onClick = { showCallNotice = true }) { Icon(Icons.Default.Call, "Позвонить", tint = Lime) }
            IconButton(onClick = { showCallNotice = true }) { Icon(Icons.Default.Videocam, "Видеозвонок", tint = White) }
        }
        Divider(color = PanelRaised, thickness = 1.dp)
        if (conversation.messages.isEmpty()) {
            Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Avatar(conversation.name, conversation.color, conversation.online, 76)
                    Spacer(Modifier.height(14.dp))
                    Text("Это начало вашего диалога", color = White, fontWeight = FontWeight.SemiBold)
                    Text("Напиши первое сообщение ${conversation.name.substringBefore(' ')}", color = Muted, fontSize = 13.sp, modifier = Modifier.padding(top = 6.dp))
                }
            }
        } else {
            LazyColumn(
                state = listState,
                modifier = Modifier.weight(1f).fillMaxWidth().padding(horizontal = 16.dp),
                contentPadding = androidx.compose.foundation.layout.PaddingValues(vertical = 18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                item { Text("СЕГОДНЯ", color = Muted, fontSize = 10.sp, letterSpacing = 1.4.sp, modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp), textAlign = androidx.compose.ui.text.style.TextAlign.Center) }
                items(conversation.messages, key = { it.id }) { msg -> MessageBubble(msg) }
            }
        }
        Row(
            Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 8.dp, vertical = 6.dp)
                .background(Color.White, RoundedCornerShape(3.dp)).padding(horizontal = 6.dp, vertical = 3.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = {}) { Text("＋", color = Muted, fontSize = 23.sp) }
            BasicTextField(
                value = draft, onValueChange = { draft = it }, modifier = Modifier.weight(1f).padding(horizontal = 4.dp),
                textStyle = TextStyle(color = White, fontSize = 14.sp),
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Send),
                keyboardActions = KeyboardActions(onSend = { if (draft.isNotBlank()) { onSend(draft.trim()); draft = "" } }),
                decorationBox = { inner -> Box { if (draft.isEmpty()) Text("Сообщение", color = Muted, fontSize = 14.sp); inner() } }
            )
            IconButton(
                onClick = { if (draft.isNotBlank()) { onSend(draft.trim()); draft = "" } },
                modifier = Modifier.size(36.dp).background(Panel, RoundedCornerShape(3.dp))
            ) { Icon(Icons.Default.Send, "Отправить", tint = Color.White, modifier = Modifier.size(17.dp)) }
        }
    }
    if (showCallNotice) {
        AlertDialog(
            onDismissRequest = { showCallNotice = false },
            containerColor = Color.White,
            title = { Text("Звонки недоступны", color = White, fontWeight = FontWeight.Bold) },
            text = { Text("В этой демо-версии нет сервера для аудио- и видеозвонков.", color = Muted) },
            confirmButton = { TextButton(onClick = { showCallNotice = false }) { Text("Понятно", color = Panel) } }
        )
    }
}

@Composable
private fun MessageBubble(message: ChatMessage) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = if (message.mine) Arrangement.End else Arrangement.Start) {
        Column(
            Modifier.fillMaxWidth(.82f).background(if (message.mine) Color(0xFFDCECF7) else Bubble, RoundedCornerShape(3.dp))
                .padding(horizontal = 11.dp, vertical = 8.dp)
        ) {
            Text(message.text, color = White, fontSize = 14.sp, lineHeight = 20.sp)
            Row(Modifier.align(Alignment.End).padding(top = 5.dp), verticalAlignment = Alignment.CenterVertically) {
                Text(message.time, color = Muted, fontSize = 10.sp)
                if (message.mine) { Spacer(Modifier.width(4.dp)); Icon(Icons.Default.DoneAll, null, tint = Lime, modifier = Modifier.size(13.dp)) }
            }
        }
    }
}

@Composable
private fun ContactsPage(chats: List<Conversation>, search: String, onSearch: (String) -> Unit, onClick: (String) -> Unit) {
    Column(Modifier.fillMaxSize()) {
        PageHeader("Контакты", "${chats.size} контактов")
        SearchField(search, onSearch, "Найти человека")
        Text("В СЕТИ", color = Muted, fontSize = 10.sp, letterSpacing = 1.4.sp, modifier = Modifier.padding(start = 22.dp, top = 22.dp, bottom = 8.dp))
        val filtered = chats.filter { it.online && it.name.contains(search, true) }
        if (filtered.isEmpty()) Text("Пока никого нет в сети", color = Muted, modifier = Modifier.padding(22.dp))
        LazyColumn {
            items(filtered, key = { it.id }) { contact -> ContactRow(contact, onClick) }
            item { Text("ВСЕ КОНТАКТЫ", color = Muted, fontSize = 10.sp, letterSpacing = 1.4.sp, modifier = Modifier.padding(start = 22.dp, top = 16.dp, bottom = 8.dp)) }
            items(chats.filter { it.name.contains(search, true) }, key = { "all-${it.id}" }) { contact -> ContactRow(contact, onClick) }
        }
    }
}

@Composable
private fun ContactRow(contact: Conversation, onClick: (String) -> Unit) {
    Row(Modifier.fillMaxWidth().clickable { onClick(contact.id) }.padding(horizontal = 22.dp, vertical = 11.dp), verticalAlignment = Alignment.CenterVertically) {
        Avatar(contact.name, contact.color, contact.online, 46)
        Spacer(Modifier.width(13.dp))
        Column(Modifier.weight(1f)) {
            Text(contact.name, color = White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
            Text(contact.handle, color = Muted, fontSize = 12.sp)
        }
        Icon(Icons.Default.ChatBubble, null, tint = Muted, modifier = Modifier.size(18.dp))
    }
}

@Composable
private fun CallsPage(chats: List<Conversation>, onCall: (String) -> Unit) {
    Column(Modifier.fillMaxSize()) {
        PageHeader("Звонки", "История вызовов")
        Row(Modifier.padding(horizontal = 22.dp, vertical = 14.dp).fillMaxWidth().background(Color.White, RoundedCornerShape(3.dp)).padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(42.dp).background(Panel, RoundedCornerShape(3.dp)), contentAlignment = Alignment.Center) {
                Icon(Icons.Default.Headphones, null, tint = Color.White, modifier = Modifier.size(19.dp))
            }
            Spacer(Modifier.width(13.dp))
            Column(Modifier.weight(1f)) {
                Text("Звони друзьям", color = White, fontWeight = FontWeight.SemiBold)
                Text("Голосовые и видеозвонки", color = Muted, fontSize = 12.sp)
            }
            Icon(Icons.Default.Videocam, null, tint = Panel)
        }
        Text("НЕДАВНИЕ", color = Muted, fontSize = 10.sp, letterSpacing = 1.4.sp, modifier = Modifier.padding(start = 22.dp, top = 14.dp, bottom = 8.dp))
        LazyColumn {
            items(chats.take(5), key = { "call-${it.id}" }) { person ->
                Row(Modifier.fillMaxWidth().clickable { onCall(person.id) }.padding(horizontal = 22.dp, vertical = 11.dp), verticalAlignment = Alignment.CenterVertically) {
                    Avatar(person.name, person.color, person.online, 46)
                    Spacer(Modifier.width(13.dp))
                    Column(Modifier.weight(1f)) {
                        Text(person.name, color = White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                        Text("Исходящий · вчера, 18:42", color = Muted, fontSize = 12.sp)
                    }
                    Icon(Icons.Default.Call, "Позвонить", tint = Panel, modifier = Modifier.size(18.dp))
                }
            }
        }
    }
}

@Composable
private fun ProfilePage() {
    var notifications by remember { mutableStateOf(true) }
    var online by remember { mutableStateOf(true) }
    Column(Modifier.fillMaxSize()) {
        PageHeader("Профиль", "Настройки аккаунта")
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp).background(Color.White, RoundedCornerShape(3.dp)).padding(18.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Box(Modifier.size(72.dp).background(Panel, RoundedCornerShape(3.dp)), contentAlignment = Alignment.Center) {
                Text("J", color = Color.White, fontSize = 30.sp, fontWeight = FontWeight.Bold)
            }
            Spacer(Modifier.height(12.dp))
            Text("Мой профиль", color = White, fontWeight = FontWeight.Bold, fontSize = 18.sp)
            Text("@my_icq_id", color = Muted, fontSize = 13.sp)
            Spacer(Modifier.height(14.dp))
            Text("ИЗМЕНИТЬ ПРОФИЛЬ", color = Panel, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = .5.sp)
        }
        Spacer(Modifier.height(18.dp))
        ProfileSetting("Статус онлайн", "Другие видят, что ты в сети", online, { online = it }, Icons.Default.Person)
        ProfileSetting("Уведомления", "Звуки и новые сообщения", notifications, { notifications = it }, Icons.Default.Notifications)
        Spacer(Modifier.height(18.dp))
        Text("О ПРИЛОЖЕНИИ", color = Muted, fontSize = 10.sp, letterSpacing = 1.4.sp, modifier = Modifier.padding(start = 22.dp, bottom = 8.dp))
        Row(Modifier.fillMaxWidth().padding(horizontal = 22.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(Icons.Default.Settings, null, tint = Muted, modifier = Modifier.size(20.dp))
            Spacer(Modifier.width(14.dp))
            Text("ICQ Messenger · демо-клиент", color = White, fontSize = 13.sp)
        }
        Text("Версия 1.0.0", color = Muted, fontSize = 12.sp, modifier = Modifier.padding(start = 56.dp))
        Spacer(Modifier.weight(1f))
        Text("Сообщения сохраняются только на этом устройстве.\nПодключение к серверу не настроено.", color = Muted, fontSize = 11.sp, lineHeight = 16.sp, modifier = Modifier.align(Alignment.CenterHorizontally).padding(bottom = 24.dp))
    }
}

@Composable
private fun ProfileSetting(title: String, subtitle: String, checked: Boolean, onChecked: (Boolean) -> Unit, icon: androidx.compose.ui.graphics.vector.ImageVector) {
    Row(Modifier.fillMaxWidth().clickable { onChecked(!checked) }.padding(horizontal = 22.dp, vertical = 9.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(icon, null, tint = Muted, modifier = Modifier.size(20.dp))
        Spacer(Modifier.width(14.dp))
        Column(Modifier.weight(1f)) {
            Text(title, color = White, fontSize = 14.sp)
            Text(subtitle, color = Muted, fontSize = 11.sp)
        }
        Switch(checked = checked, onCheckedChange = onChecked)
    }
}

@Composable
private fun PageHeader(title: String, subtitle: String) {
    Column(Modifier.fillMaxWidth().background(Panel).padding(horizontal = 18.dp, vertical = 11.dp)) {
        Text(title, color = Color.White, fontSize = 19.sp, fontWeight = FontWeight.Bold)
        Text(subtitle, color = Color(0xFFD7EAF7), fontSize = 10.sp, modifier = Modifier.padding(top = 2.dp))
    }
}

@Composable
private fun EmptyState(title: String, subtitle: String) {
    Column(Modifier.fillMaxWidth().padding(top = 60.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Text(title, color = White, fontWeight = FontWeight.SemiBold)
        Text(subtitle, color = Muted, fontSize = 13.sp, modifier = Modifier.padding(top = 5.dp))
    }
}

@Composable
private fun NewChatDialog(contacts: List<Conversation>, onDismiss: () -> Unit, onSelect: (String) -> Unit) {
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = Color.White,
        title = { Text("Новый чат", color = White, fontWeight = FontWeight.Bold) },
        text = {
            Column {
                Text("Выбери контакт", color = Muted, fontSize = 13.sp, modifier = Modifier.padding(bottom = 10.dp))
                contacts.take(5).forEach { person ->
                    Row(Modifier.fillMaxWidth().clickable { onSelect(person.id) }.padding(vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Avatar(person.name, person.color, person.online, 38)
                        Spacer(Modifier.width(11.dp))
                        Column {
                            Text(person.name, color = White, fontSize = 14.sp)
                            Text(person.handle, color = Muted, fontSize = 11.sp)
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = onDismiss) { Text("Закрыть", color = Panel) } }
    )
}

private fun loadConversations(context: android.content.Context): List<Conversation> {
    val saved = context.getSharedPreferences("icq_local", 0).getString("conversations", null)
    if (saved != null) {
        return runCatching {
            val array = JSONArray(saved)
            (0 until array.length()).map { i ->
                val o = array.getJSONObject(i)
                val messagesJson = o.optJSONArray("messages") ?: JSONArray()
                val messages = (0 until messagesJson.length()).map { j ->
                    val m = messagesJson.getJSONObject(j)
                    ChatMessage(m.optString("id", UUID.randomUUID().toString()), m.optString("text"), m.optBoolean("mine"), m.optString("time"))
                }
                Conversation(
                    id = o.getString("id"), name = o.getString("name"), handle = o.optString("handle"),
                    online = o.optBoolean("online"), color = Color(o.optLong("color", 0xFF5865F2).toULong()),
                    preview = o.optString("preview"), time = o.optString("time"), unread = o.optInt("unread"), messages = messages
                )
            }
        }.getOrElse { seedConversations() }
    }
    return seedConversations()
}

private fun saveConversations(context: android.content.Context, conversations: List<Conversation>) {
    val array = JSONArray()
    conversations.forEach { c ->
        val messages = JSONArray()
        c.messages.forEach { m -> messages.put(JSONObject().put("id", m.id).put("text", m.text).put("mine", m.mine).put("time", m.time)) }
        array.put(JSONObject().put("id", c.id).put("name", c.name).put("handle", c.handle).put("online", c.online)
            .put("color", c.color.value.toLong()).put("preview", c.preview).put("time", c.time).put("unread", c.unread).put("messages", messages))
    }
    context.getSharedPreferences("icq_local", 0).edit().putString("conversations", array.toString()).apply()
}

private fun seedConversations() = listOf(
    Conversation("anya", "Аня Смирнова", "@anyasmile", true, Color(0xFFB779E2), "Уже выхожу! Буду через 10 минут", "12:41", 2,
        listOf(ChatMessage(text = "Ты сегодня свободен?", mine = false, time = "12:38"), ChatMessage(text = "Да, конечно!", mine = true, time = "12:39"), ChatMessage(text = "Уже выхожу! Буду через 10 минут", mine = false, time = "12:41"))),
    Conversation("max", "Максим Орлов", "@max_orlov", true, Color(0xFF5E9CE6), "Скинул тебе ссылку 👀", "11:08", 1,
        listOf(ChatMessage(text = "Посмотри, что нашёл", mine = false, time = "11:06"), ChatMessage(text = "Скинул тебе ссылку 👀", mine = false, time = "11:08"))),
    Conversation("mom", "Мама", "@mama", false, Color(0xFFE89C68), "Не забудь купить хлеб 🍞", "Вчера", 0,
        listOf(ChatMessage(text = "Не забудь купить хлеб 🍞", mine = false, time = "19:22"))),
    Conversation("artem", "Артём К.", "@artem_k", true, Color(0xFF46B8A8), "Ахах, точно!", "Вт", 0,
        listOf(ChatMessage(text = "Вот это совпадение", mine = true, time = "17:31"), ChatMessage(text = "Ахах, точно!", mine = false, time = "17:33"))),
    Conversation("lena", "Лена Волкова", "@lenav", false, Color(0xFFEA7088), "Фото", "Пн", 0),
    Conversation("work", "Команда проекта", "6 участников", true, Color(0xFF7986CB), "Игорь: готово к релизу", "Пн", 0)
)
