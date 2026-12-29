import java.io.*;
import java.util.*;

public class Main {
    static String shortest(String s) {
        //@ start
        int n = s.length(), k = 0;
        int[] border = new int[n];
        for (int i = 1; i < n; i++) {
            //@ shorter
            while (k > 0 && s.charAt(i) != s.charAt(k)) k = border[k - 1];
            //@ longer
            if (s.charAt(i) == s.charAt(k)) k++;
            border[i] = k;
        //@ -
        }
        //@ turn
        String back = new StringBuilder(s).reverse().toString();
        k = 0;
        for (char c : back.toCharArray()) {
            //@ slide
            while (k > 0 && c != s.charAt(k)) k = border[k - 1];
            //@ match
            if (c == s.charAt(k)) k++;
        //@ -
        }
        //@ done
        return back.substring(0, n - k) + s;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(shortest(in.readLine().trim()));
    //@ -
    }
}
