import java.io.*;
import java.util.*;

public class Main {
    static boolean containsPermutation(String pattern, String text) {
        //@ start
        int[] need = new int[26], have = new int[26];
        for (char c : pattern.toCharArray()) need[c - 'a']++;
        int size = pattern.length();
        for (int i = 0; i < text.length(); i++) {
            //@ enter
            have[text.charAt(i) - 'a']++;
            //@ leave
            if (i >= size) have[text.charAt(i - size) - 'a']--;
            //@ compare
            if (Arrays.equals(have, need)) return true;
        //@ -
        }
        //@ done
        return false;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String pattern = in.readLine().trim(), text = in.readLine().trim();
        System.out.println(containsPermutation(pattern, text));
    //@ -
    }
}
