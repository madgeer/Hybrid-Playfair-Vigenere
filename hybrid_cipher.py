import re

CHAR_SET = "abcdefghijklmnopqrstuvwxyz0123456789"

def clean_input(text):
    """Membersihkan input: lowercase dan hanya ambil a-z, 0-9."""
    return re.sub(r'[^a-z0-9]', '', text.lower())

def generate_key_table(key):
    """Membuat matriks 6x6 berdasarkan kunci yang diberikan."""
    key = clean_input(key)
    used = []
    
    # Masukkan karakter unik dari kunci
    for char in key:
        if char not in used:
            used.append(char)
            
    # Masukkan sisa karakter dari CHAR_SET
    for char in CHAR_SET:
        if char not in used:
            used.append(char)
            
    # Reshape menjadi list of lists (matriks 2D) 6x6
    return [used[i:i+6] for i in range(0, 36, 6)]

def find_position(matrix, char):
    """Mencari baris dan kolom karakter dalam matriks."""
    for r in range(6):
        for c in range(6):
            if matrix[r][c] == char:
                return r, c
    return 0, 0

def playfair_encrypt(plain_text, matrix):
    """Enkripsi menggunakan aturan Playfair 6x6."""
    text = list(plain_text)
    
    # Handle huruf kembar dalam satu pasangan (digraf)
    i = 0
    while i < len(text) - 1:
        if text[i] == text[i+1]:
            text.insert(i + 1, 'x')
        i += 2
        
    # Padding jika panjang ganjil
    if len(text) % 2 != 0:
        text.append('x')
        
    result = []
    for i in range(0, len(text), 2):
        r1, c1 = find_position(matrix, text[i])
        r2, c2 = find_position(matrix, text[i+1])
        
        if r1 == r2: # Baris sama
            result.append(matrix[r1][(c1 + 1) % 6])
            result.append(matrix[r2][(c2 + 1) % 6])
        elif c1 == c2: # Kolom sama
            result.append(matrix[(r1 + 1) % 6][c1])
            result.append(matrix[(r2 + 1) % 6][c2])
        else: # Persegi panjang
            result.append(matrix[r1][c2])
            result.append(matrix[r2][c1])
            
    return "".join(result)

def vigenere_layer(text, v_key):
    """Enkripsi tambahan dengan Vigenere (Modulo 36)."""
    result = []
    v_key = clean_input(v_key)
    
    for i in range(len(text)):
        p_idx = CHAR_SET.find(text[i])
        k_idx = CHAR_SET.find(v_key[i % len(v_key)])
        
        # Rumus: (P + K) mod 36
        c_idx = (p_idx + k_idx) % 36
        result.append(CHAR_SET[c_idx])
        
    return "".join(result)

def hybrid_encrypt(message, p_key, v_key):
    """Main function untuk enkripsi hybrid."""
    msg = clean_input(message)
    
    # Tahap 1: Playfair
    matrix = generate_key_table(p_key)
    pf_result = playfair_encrypt(msg, matrix)
    
    # Tahap 2: Vigenere
    final_cipher = vigenere_layer(pf_result, v_key)
    return final_cipher

def vigenere_decrypt(text, v_key):
    """Membalikkan proses Vigenere (Modulo 36)."""
    result = []
    v_key = clean_input(v_key)
    for i in range(len(text)):
        c_idx = CHAR_SET.find(text[i])
        k_idx = CHAR_SET.find(v_key[i % len(v_key)])
        
        # Rumus: (C - K + 36) mod 36
        p_idx = (c_idx - k_idx + 36) % 36
        result.append(CHAR_SET[p_idx])
    return "".join(result)

def playfair_decrypt(cipher_text, matrix):
    """Membalikkan aturan Playfair 6x6."""
    text = list(cipher_text)
    result = []
    
    for i in range(0, len(text), 2):
        r1, c1 = find_position(matrix, text[i])
        r2, c2 = find_position(matrix, text[i+1])
        
        if r1 == r2: # Baris sama: Geser KIRI
            result.append(matrix[r1][(c1 - 1 + 6) % 6])
            result.append(matrix[r2][(c2 - 1 + 6) % 6])
        elif c1 == c2: # Kolom sama: Geser ATAS
            result.append(matrix[(r1 - 1 + 6) % 6][c1])
            result.append(matrix[(r2 - 1 + 6) % 6][c2])
        else: # Persegi panjang: Tetap (tukar kolom)
            result.append(matrix[r1][c2])
            result.append(matrix[r2][c1])
            
    return "".join(result)

def hybrid_decrypt(cipher_text, p_key, v_key):
    """Main function untuk dekripsi hybrid."""
    # 1. Balikkan Vigenere
    v_result = vigenere_decrypt(cipher_text, v_key)
    
    # 2. Balikkan Playfair
    matrix = generate_key_table(p_key)
    final_plain = playfair_decrypt(v_result, matrix)
    
    return final_plain

# --- TEST RUN ---
key_pf = "solo67"
key_vg = "isola"
pesan = "Lebaran2026"

cipher = hybrid_encrypt(pesan, key_pf, key_vg)
plain = hybrid_decrypt(cipher, key_pf, key_vg)

print(f"Pesan Asli     : {pesan}")
print(f"Kunci Playfair : {key_pf}")
print(f"Kunci Vigenere : {key_vg}")
print(f"Hasil Cipher   : {cipher}")
print(f"Terdekripsi  : {plain}")