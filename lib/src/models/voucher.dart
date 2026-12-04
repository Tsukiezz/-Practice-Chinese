class Voucher {
  const Voucher({
    required this.code,
    required this.discountPercent,
    required this.isFreeMonth,
    this.createdAt,
    this.expiresAt,
    this.usedAt,
    this.status,
  });

  final String code;
  final int discountPercent;
  final bool isFreeMonth;
  final int? createdAt;
  final int? expiresAt;
  final int? usedAt;
  final String? status;

  String get benefit => isFreeMonth
      ? 'Miễn phí 1 tháng Premium'
      : 'Giảm $discountPercent% Premium';

  factory Voucher.fromJson(Map<String, dynamic> json) => Voucher(
        code: json['code'] as String,
        discountPercent: (json['discount_percent'] as num).toInt(),
        isFreeMonth:
            json['is_free_month'] == 1 || json['is_free_month'] == true,
        createdAt: (json['created_at'] as num?)?.toInt(),
        expiresAt: (json['expires_at'] as num?)?.toInt(),
        usedAt: (json['used_at'] as num?)?.toInt(),
        status: json['status'] as String?,
      );

  static Voucher? fromReward(Object? json) =>
      json is Map<String, dynamic> ? Voucher.fromJson(json) : null;
}

class VoucherHistory {
  const VoucherHistory({required this.received, required this.used});

  final List<Voucher> received;
  final List<Voucher> used;

  factory VoucherHistory.fromJson(Map<String, dynamic> json) {
    List<Voucher> read(String key) => (json[key] as List<dynamic>)
        .map((item) => Voucher.fromJson(item as Map<String, dynamic>))
        .toList(growable: false);
    return VoucherHistory(received: read('received'), used: read('used'));
  }
}
