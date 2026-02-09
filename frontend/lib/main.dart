import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/material.dart';

import 'api_client.dart';
import 'firebase_options.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  runApp(const App());
}

class App extends StatelessWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'AI Lesson Planner',
      theme: ThemeData(colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo)),
      home: const RootPage(),
    );
  }
}

class RootPage extends StatelessWidget {
  const RootPage({super.key});

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<User?>(
      stream: FirebaseAuth.instance.authStateChanges(),
      builder: (context, snapshot) {
        final user = snapshot.data;
        if (user == null) return const SignInPage();
        return const HomePage();
      },
    );
  }
}

class SignInPage extends StatefulWidget {
  const SignInPage({super.key});

  @override
  State<SignInPage> createState() => _SignInPageState();
}

class _SignInPageState extends State<SignInPage> {
  final _email = TextEditingController();
  final _password = TextEditingController();
  String? _error;
  bool _busy = false;

  Future<void> _signIn() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await FirebaseAuth.instance.signInWithEmailAndPassword(
        email: _email.text.trim(),
        password: _password.text,
      );
    } on FirebaseAuthException catch (e) {
      setState(() => _error = e.message ?? e.code);
    } finally {
      setState(() => _busy = false);
    }
  }

  Future<void> _register() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await FirebaseAuth.instance.createUserWithEmailAndPassword(
        email: _email.text.trim(),
        password: _password.text,
      );
    } on FirebaseAuthException catch (e) {
      setState(() => _error = e.message ?? e.code);
    } finally {
      setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 420),
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Text('AI Lesson Planner', style: TextStyle(fontSize: 28, fontWeight: FontWeight.w600)),
                const SizedBox(height: 24),
                TextField(controller: _email, decoration: const InputDecoration(labelText: 'Email')),
                const SizedBox(height: 12),
                TextField(
                  controller: _password,
                  obscureText: true,
                  decoration: const InputDecoration(labelText: 'Password'),
                ),
                const SizedBox(height: 16),
                if (_error != null) ...[
                  Text(_error!, style: const TextStyle(color: Colors.red)),
                  const SizedBox(height: 12),
                ],
                Row(
                  children: [
                    Expanded(
                      child: ElevatedButton(
                        onPressed: _busy ? null : _signIn,
                        child: _busy ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2)) : const Text('Sign in'),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: OutlinedButton(
                        onPressed: _busy ? null : _register,
                        child: const Text('Register'),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  // For local dev: http://localhost:8000
  final _api = ApiClient(baseUrl: const String.fromEnvironment('API_BASE_URL', defaultValue: 'http://localhost:8000'));

  final _grade = TextEditingController(text: '5');
  final _topic = TextEditingController(text: 'Fractions');
  final _standards = TextEditingController();
  final _tone = TextEditingController(text: 'Friendly, clear');

  String? _result;
  String? _error;
  bool _busy = false;
  bool _loadingHistory = false;
  List<dynamic> _history = const [];

  Future<void> _generate() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final json = await _api.postJson('/api/generate', {
        'grade': _grade.text.trim(),
        'topic': _topic.text.trim(),
        'standards': _standards.text.trim().isEmpty ? null : _standards.text.trim(),
        'tone': _tone.text.trim().isEmpty ? null : _tone.text.trim(),
      });
      setState(() => _result = (json['raw_markdown'] as String?) ?? json.toString());
      await _loadHistory();
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      setState(() => _busy = false);
    }
  }

  Future<void> _loadHistory() async {
    setState(() {
      _loadingHistory = true;
      _error = null;
    });
    try {
      final list = await _api.getJsonList('/api/history');
      setState(() => _history = list);
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      setState(() => _loadingHistory = false);
    }
  }

  Future<void> _openCheckout() async {
    try {
      final json = await _api.postJson('/api/billing/create-checkout', {});
      final url = json['url'] as String?;
      if (!mounted) return;
      showDialog(
        context: context,
        builder: (_) => AlertDialog(
          title: const Text('Checkout'),
          content: SelectableText(url ?? 'Missing URL'),
          actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('Close'))],
        ),
      );
    } catch (e) {
      setState(() => _error = e.toString());
    }
  }

  Future<void> _openPortal() async {
    try {
      final json = await _api.postJson('/api/billing/create-portal', {});
      final url = json['url'] as String?;
      if (!mounted) return;
      showDialog(
        context: context,
        builder: (_) => AlertDialog(
          title: const Text('Billing portal'),
          content: SelectableText(url ?? 'Missing URL'),
          actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('Close'))],
        ),
      );
    } catch (e) {
      setState(() => _error = e.toString());
    }
  }

  @override
  Widget build(BuildContext context) {
    final user = FirebaseAuth.instance.currentUser!;
    return Scaffold(
      appBar: AppBar(
        title: const Text('AI Lesson Planner'),
        actions: [
          TextButton(
            onPressed: _loadingHistory ? null : _loadHistory,
            child: const Text('Refresh history'),
          ),
          TextButton(
            onPressed: () => FirebaseAuth.instance.signOut(),
            child: const Text('Sign out'),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          Text('Signed in as ${user.email ?? user.uid}'),
          const SizedBox(height: 16),
          Wrap(
            spacing: 12,
            runSpacing: 12,
            children: [
              SizedBox(width: 260, child: TextField(controller: _grade, decoration: const InputDecoration(labelText: 'Grade'))),
              SizedBox(width: 520, child: TextField(controller: _topic, decoration: const InputDecoration(labelText: 'Topic'))),
              SizedBox(width: 520, child: TextField(controller: _standards, decoration: const InputDecoration(labelText: 'Standards (optional)'))),
              SizedBox(width: 520, child: TextField(controller: _tone, decoration: const InputDecoration(labelText: 'Tone (optional)'))),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              ElevatedButton(
                onPressed: _busy ? null : _generate,
                child: _busy
                    ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text('Generate'),
              ),
              const SizedBox(width: 12),
              OutlinedButton(onPressed: _openCheckout, child: const Text('Upgrade (Checkout)')),
              const SizedBox(width: 12),
              OutlinedButton(onPressed: _openPortal, child: const Text('Billing Portal')),
            ],
          ),
          const SizedBox(height: 16),
          if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
          if (_result != null) ...[
            const SizedBox(height: 12),
            const Text('Result (Markdown)', style: TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            SelectableText(_result!),
          ],
          const SizedBox(height: 24),
          Row(
            children: [
              const Text('History', style: TextStyle(fontWeight: FontWeight.w600)),
              const SizedBox(width: 12),
              if (_loadingHistory) const SizedBox(height: 16, width: 16, child: CircularProgressIndicator(strokeWidth: 2)),
            ],
          ),
          const SizedBox(height: 8),
          if (_history.isEmpty)
            const Text('No generations yet.')
          else
            ..._history.map((item) {
              final grade = item['grade']?.toString() ?? '';
              final topic = item['topic']?.toString() ?? '';
              final createdAt = item['created_at']?.toString() ?? '';
              final raw = item['raw_markdown']?.toString() ?? '';
              return Card(
                child: ListTile(
                  title: Text('$grade • $topic'),
                  subtitle: Text(createdAt),
                  onTap: () => setState(() => _result = raw),
                ),
              );
            }),
        ],
      ),
    );
  }
}

