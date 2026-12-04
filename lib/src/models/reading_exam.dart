import 'voucher.dart';

class ReadingQuestion {
  const ReadingQuestion({
    required this.id,
    required this.section,
    required this.prompt,
    required this.options,
    this.questionType,
    this.weight = 1,
    this.audioUrl = '',
    this.transcript = '',
    this.explanation = '',
  });

  final String id;
  final String section;
  final String prompt;
  final List<String> options;
  final String? questionType;
  final double weight;
  final String audioUrl;
  final String transcript;
  final String explanation;

  factory ReadingQuestion.fromJson(Map<String, dynamic> json) {
    return ReadingQuestion(
      id: json['id'] as String,
      section: json['section'] as String,
      prompt: json['prompt'] as String,
      options: (json['options'] as List<dynamic>? ?? const [])
          .map((option) => option as String)
          .toList(growable: false),
      questionType: json['question_type'] as String?,
      weight: (json['weight'] as num?)?.toDouble() ?? 1,
      audioUrl: _audioUrl(json['audio_url'] as String? ?? ''),
      transcript: (json['transcript'] as String? ?? ''),
      explanation: (json['explanation'] as String? ?? ''),
    );
  }

  static String _audioUrl(String value) {
    if (value.isEmpty) return value;
    const configured = String.fromEnvironment('HANZIGO_API_URL');
    final base = configured.isEmpty ? Uri.base : Uri.parse(configured);
    if (value.startsWith('/')) {
      return base.resolve(value).toString();
    }
    if (value.contains('translate.google.com')) {
      try {
        final uri = Uri.parse(value);
        final q = uri.queryParameters['q'];
        if (q != null && q.isNotEmpty) {
          return base.resolve('/api/tts?text=${Uri.encodeComponent(q)}').toString();
        }
      } catch (_) {}
    }
    return value;
  }
}

class ReadingExam {
  const ReadingExam({
    required this.id,
    required this.title,
    required this.hsk,
    required this.durationMinutes,
    required this.version,
    required this.questions,
  });

  final int id;
  final String title;
  final int hsk;
  final int durationMinutes;
  final int version;
  final List<ReadingQuestion> questions;

  factory ReadingExam.fromJson(Map<String, dynamic> json) {
    return ReadingExam(
      id: json['id'] as int,
      title: json['title'] as String,
      hsk: json['hsk'] as int,
      durationMinutes: json['duration_minutes'] as int,
      version: json['version'] as int,
      questions: (json['questions'] as List<dynamic>)
          .map((question) => ReadingQuestion.fromJson(
                question as Map<String, dynamic>,
              ))
          .toList(growable: false),
    );
  }
}

class ReadingReviewItem {
  const ReadingReviewItem({
    required this.id,
    required this.prompt,
    required this.answer,
    required this.submittedAnswer,
    required this.explanation,
    this.transcript = '',
    this.questionType,
    this.score,
  });

  final String id;
  final String prompt;
  final String answer;
  final String submittedAnswer;
  final String explanation;
  final String transcript;
  final String? questionType;
  final double? score;

  bool get isCorrect =>
      score != null ? score! >= 80 : answer.trim() == submittedAnswer.trim();
}

class ReadingResult {
  const ReadingResult({
    required this.id,
    required this.score,
    required this.feedback,
    required this.reviewItems,
    this.rewardVoucher,
  });

  final int id;
  final double score;
  final String feedback;
  final List<ReadingReviewItem> reviewItems;
  final Voucher? rewardVoucher;
}
