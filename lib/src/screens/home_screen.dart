import 'package:flutter/material.dart';
import '../services/auth_service.dart';
import '../theme/app_theme.dart';
import '../widgets/handwriting_sample_card.dart';
import '../widgets/hanzigo_premium_card.dart';
import '../widgets/learning_status.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({
    super.key,
    required this.onOpenLessons,
    this.userName = '',
    this.onOpenHandwritingSample,
    this.active = true,
    this.onOpenListening,
    this.onOpenReading,
    this.onOpenDictionary,
    this.onOpenProfile,
    this.onOpenAiExam,
    this.user,
    this.token,
    this.apiBaseUrl,
    this.onRefreshUser,
  });
  final String userName;
  final VoidCallback? onOpenHandwritingSample;
  final bool active;
  final AuthUser? user;
  final String? token;
  final String? apiBaseUrl;
  final VoidCallback? onRefreshUser;
  final VoidCallback onOpenLessons;
  final VoidCallback? onOpenListening,
      onOpenReading,
      onOpenDictionary,
      onOpenProfile,
      onOpenAiExam;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final shortcuts = [
      (
        'Bài học',
        'Theo cấp độ HSK',
        Icons.menu_book_rounded,
        const Color(0xFFDEF0DC),
        onOpenLessons
      ),
      (
        'Luyện nghe',
        'Nghe và hiểu hội thoại',
        Icons.headphones_rounded,
        const Color(0xFFFFEDCF),
        onOpenListening
      ),
      (
        'Luyện đọc phát âm AI',
        'Đọc và nhận phản hồi',
        Icons.record_voice_over_rounded,
        const Color(0xFFE4E9FD),
        onOpenReading
      ),
      (
        'Viết tay',
        'Tra chữ và luyện nét',
        Icons.draw_rounded,
        const Color(0xFFFBE5D9),
        onOpenDictionary
      ),
      (
        'Kiểm tra AI',
        'Tạo đề theo kỹ năng',
        Icons.fact_check_rounded,
        const Color(0xFFDFEFEB),
        onOpenAiExam
      ),
      (
        'Tiến độ học tập',
        'Xem kết quả của bạn',
        Icons.insights_rounded,
        const Color(0xFFF0E6F5),
        onOpenProfile
      ),
    ];
    return SafeArea(
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 840),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 12, 20, 28),
            children: [
              VietnamGreeting(name: userName),
              const SizedBox(height: 22),
              Container(
                padding: const EdgeInsets.all(22),
                decoration: BoxDecoration(
                  gradient: AppTheme.bannerGradient(context),
                  borderRadius: BorderRadius.circular(26),
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Học theo cấp HSK',
                              style: TextStyle(
                                color: Colors.white,
                                fontSize: 24,
                                height: 1.2,
                                fontWeight: FontWeight.w800,
                              )),
                          const SizedBox(height: 10),
                          const Text(
                              'Từ vựng, mẫu câu và bài tập\ncho từng cấp độ.',
                              style: TextStyle(
                                  color: Color(0xFFD8E9DD),
                                  fontSize: 14,
                                  height: 1.5)),
                          const SizedBox(height: 18),
                          FilledButton.icon(
                            onPressed: onOpenLessons,
                            style: FilledButton.styleFrom(
                              backgroundColor: const Color(0xFFDCECBA),
                              foregroundColor: const Color(0xFF173C2D),
                              minimumSize: const Size(0, 46),
                            ),
                            icon: const Icon(Icons.arrow_forward_rounded,
                                size: 18),
                            label: const Text('Bắt đầu học'),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 12),
                    const ExcludeSemantics(
                      child: Text('学',
                          style: TextStyle(
                            fontSize: 78,
                            height: 1,
                            color: Color(0xFFAAC8AB),
                            fontWeight: FontWeight.w500,
                          )),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 22),
              HandwritingSampleCard(
                active: active,
                onPractice: onOpenHandwritingSample ?? onOpenDictionary,
              ),
              const SizedBox(height: 28),
              Text('Luyện kỹ năng',
                  style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 14),
              LayoutBuilder(builder: (context, constraints) {
                final columns = constraints.maxWidth >= 650 ? 3 : 2;
                final width =
                    (constraints.maxWidth - 12 * (columns - 1)) / columns;
                return Wrap(
                  spacing: 12,
                  runSpacing: 12,
                  children: [
                    for (final (title, subtitle, icon, tint, action)
                        in shortcuts)
                      SizedBox(
                        width: width,
                        child: Material(
                          color: colors.surfaceContainerLowest,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(22),
                            side: BorderSide(
                                color: colors.outlineVariant
                                    .withValues(alpha: .55)),
                          ),
                          clipBehavior: Clip.antiAlias,
                          child: InkWell(
                            onTap: action,
                            child: Padding(
                              padding: const EdgeInsets.all(16),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Container(
                                    padding: const EdgeInsets.all(10),
                                    decoration: BoxDecoration(
                                        color: tint,
                                        borderRadius:
                                            BorderRadius.circular(14)),
                                    child: Icon(icon,
                                        color: const Color(0xFF254E3D),
                                        size: 23),
                                  ),
                                  const SizedBox(height: 16),
                                  Text(title,
                                      style: const TextStyle(
                                          fontWeight: FontWeight.w800,
                                          fontSize: 16)),
                                  const SizedBox(height: 5),
                                  Text(subtitle,
                                      style: TextStyle(
                                          color: colors.onSurfaceVariant,
                                          fontSize: 12,
                                          height: 1.4)),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ),
                  ],
                );
              }),
              const SizedBox(height: 24),
              if (apiBaseUrl?.isNotEmpty == true)
                HanziGoPremiumCard(
                  user: user,
                  token: token,
                  apiBaseUrl: apiBaseUrl!,
                  onUserUpdated: onRefreshUser,
                  margin: EdgeInsets.zero,
                ),
            ],
          ),
        ),
      ),
    );
  }
}
